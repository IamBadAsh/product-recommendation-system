from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from sqlalchemy.engine.url import URL

from ML.ProductRecommender import ProductRecommender
from database_connect.models import DBConnection
import json
import psycopg2
import pandas as pd
# =========================
# PAGE VIEW
# =========================
@login_required
def model_training(request):
    return render(request, "model_training.html")


# =========================
# USER SOURCES
# =========================
@login_required
def get_user_sources(request):
    connections = DBConnection.objects.filter(user=request.user)

    data = []
    for c in connections:
        data.append({
            "id": c.id,
            "label": f"{c.database} ({c.selected_view})"
        })

    return JsonResponse({"sources": data})


# =========================
# LOAD DATA SOURCE (OPTIONAL PREVIEW ONLY)
# =========================
@require_POST
@login_required
def load_source_data(request):

    conn_id = request.POST.get("connection_id")

    try:
        conn_obj = DBConnection.objects.get(id=conn_id, user=request.user)
    except DBConnection.DoesNotExist:
        return JsonResponse({
            "status": "error",
            "message": "Invalid data source"
        })

    # connect DB
    conn = psycopg2.connect(
        host=conn_obj.host,
        port=conn_obj.port,
        database=conn_obj.database,
        user=conn_obj.username,
        password=conn_obj.password
    )

    cur = conn.cursor()

    # safe view name handling
    view_name = conn_obj.selected_view.replace('"', '')

    cur.execute(f'SELECT * FROM "{view_name}" LIMIT 200')

    columns = [desc[0] for desc in cur.description]
    rows = cur.fetchall()

    conn.close()

    # -------------------------
    # OPTIONAL: store reference only (NOT full data)
    # -------------------------
    request.session["training_source_id"] = conn_obj.id

    return JsonResponse({
        "status": "success",
        "columns": columns,
        "rows": rows,
        "row_count": len(rows)
    })


# =========================
# START TRAINING (REAL ML PIPELINE)
# =========================
@require_POST
@login_required
def start_training(request):

    source_id = request.session.get("training_source_id")

    if not source_id:
        return JsonResponse({
            "status": "error",
            "message": "No data source selected"
        })

    try:
        conn_obj = DBConnection.objects.get(id=source_id, user=request.user)
    except DBConnection.DoesNotExist:
        return JsonResponse({
            "status": "error",
            "message": "Data source not found"
        })

    # =========================
    # ENSURE ONLY ONE ACTIVE CONNECTION PER USER
    # =========================
    from django.db import transaction

    with transaction.atomic():
        DBConnection.objects.filter(
            user=request.user,
            in_use=True
        ).update(in_use=False)

        conn_obj.in_use = True
        conn_obj.save(update_fields=["in_use"])

    # =========================
    # READ REQUEST BODY (FEATURES)
    # =========================
    try:
        body = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        body = {}

    selected_features = body.get("features", [])

    # =========================
    # CONNECT DB
    # =========================
    conn = psycopg2.connect(
        host=conn_obj.host,
        port=conn_obj.port,
        database=conn_obj.database,
        user=conn_obj.username,
        password=conn_obj.password
    )

    db_url = URL.create(
        drivername="postgresql+psycopg2",
        username=conn_obj.username,
        password=conn_obj.password,
        host=conn_obj.host,
        port=conn_obj.port,
        database=conn_obj.database,
    )

    cur = conn.cursor()

    view_name = conn_obj.selected_view.replace('"', '')

    # =========================
    # GET ALL COLUMNS (SAFE LIST)
    # =========================
    cur.execute(f'SELECT * FROM "{view_name}" LIMIT 1')
    all_columns = [desc[0] for desc in cur.description]

    # =========================
    # DEFAULT: USE ALL FEATURES
    # =========================
    if not selected_features:
        selected_features = all_columns

    # =========================
    # SANITIZE FEATURES
    # =========================
    safe_features = [c for c in selected_features if c in all_columns]

    if not safe_features:
        conn.close()
        return JsonResponse({
            "status": "error",
            "message": "No valid features selected"
        })

    # =========================
    # BUILD SAFE SQL QUERY
    # =========================
    column_sql = ",".join([f'"{c}"' for c in safe_features])

    cur.execute(f'SELECT {column_sql} FROM "{view_name}"')

    rows = cur.fetchall()
    columns = [desc[0] for desc in cur.description]

    conn.close()

    # =========================
    # CREATE DATAFRAME
    # =========================
    df = pd.DataFrame(rows, columns=columns)

    if df.empty:
        return JsonResponse({
            "status": "error",
            "message": "No data found for training"
        })

    # =========================
    # TRAIN MODEL
    # =========================
    model = ProductRecommender(view_name=view_name,conn_string=db_url,selected_features=safe_features,user_id=request.user.id)

    return JsonResponse({
        "status": "success",
        "message": f"Model trained successfully on {df.shape[0]} rows using {len(safe_features)} features"
    })