
import psycopg2
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import JsonResponse

from .models import DBConnection

@login_required(login_url='auth')
def db_connect(request):
    return render(request, "db_connect.html")


def test_connection(request):
        if request.method == "POST":

            host = request.POST.get("host")
            port = request.POST.get("port")
            dbname = request.POST.get("database")
            user = request.POST.get("username")
            password = request.POST.get("password")

            try:
                conn = psycopg2.connect(
                    host=host,
                    port=port,
                    database=dbname,
                    user=user,
                    password=password
                )
                conn.close()

                return JsonResponse({
                    "status": "success",
                    "message": "Connection successful"
                })

            except Exception as e:
                return JsonResponse({
                    "status": "error",
                    "message": str(e)
                })

def fetch_schema(request):
    if request.method == "POST":

        conn = psycopg2.connect(
            host=request.POST.get("host"),
            port=request.POST.get("port"),
            database=request.POST.get("database"),
            user=request.POST.get("username"),
            password=request.POST.get("password"),
        )

        cur = conn.cursor()

        # TABLES
        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
        """)
        tables = [row[0] for row in cur.fetchall()]

        # VIEWS
        cur.execute("""
            SELECT table_name
            FROM information_schema.views
            WHERE table_schema = 'public'
        """)
        views = [row[0] for row in cur.fetchall()]

        conn.close()

        return JsonResponse({
            "tables": tables,
            "views": views
        })

def fetch_view_data(request):
    if request.method == "POST":

        view_name = request.POST.get("view")

        conn = psycopg2.connect(
            host=request.POST.get("host"),
            port=request.POST.get("port"),
            database=request.POST.get("database"),
            user=request.POST.get("username"),
            password=request.POST.get("password"),
        )

        cur = conn.cursor()

        # LIMIT to avoid memory crash
        cur.execute(f'SELECT * FROM "{view_name}" LIMIT 100')

        columns = [desc[0] for desc in cur.description]
        rows = cur.fetchall()

        conn.close()

        return JsonResponse({
            "columns": columns,
            "rows": rows
        })

@login_required
def save_connection(request):
    if request.method == "POST":

        host = request.POST.get("host")
        port = request.POST.get("port")
        database = request.POST.get("database")
        username = request.POST.get("username")
        password = request.POST.get("password")
        view = request.POST.get("view")

        DBConnection.objects.create(
            user=request.user,
            host=host,
            port=port,
            database=database,
            username=username,
            password=password,
            selected_view=view
        )

        return JsonResponse({
            "status": "success",
            "message": "Connection saved successfully"
        })