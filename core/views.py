from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.conf import settings
from django.shortcuts import redirect, render

import psycopg2
from psycopg2 import sql

from .forms import LoginForm, RegisterForm
from .permissions import get_user_governance_level, get_user_location_context
from .location_data import get_district_id


def _format_column_names(columns):
    """Replace underscores with spaces in column names for display."""
    return [col.replace("_", " ") for col in columns]


def _get_location_filter_clause(user):
    """
    Build WHERE clause from user's governance level and registered location.
    - aww users are filtered by awc_id
    - mandal users are filtered by mandal_id
    - other users fall back to district_id filter when district is available
    Returns: (where_clause_sql, where_params)
    """
    profile = user.profile if hasattr(user, "profile") else None
    if not profile:
        return "", []

    if profile.governance_level == "aww":
        awc_value = (profile.anganwadi_centre or "").strip()
        if not awc_value:
            # Fail closed for AWW users without a mapped centre id.
            return "1 = 0", []
        awc_value = awc_value.upper()
        if awc_value.startswith("AWW_"):
            awc_value = "AWS_" + awc_value[4:]
        where_clause = "REPLACE(UPPER(TRIM(awc_id)), 'AWW_', 'AWS_') = %s"
        return where_clause, [awc_value]

    if profile.governance_level == "mandal" and profile.mandal_name:
        mandal_value = profile.mandal_name.strip()
        if mandal_value.lower().endswith(" mandal"):
            mandal_value = mandal_value[: -len(" mandal")].strip()
        where_clause = "LOWER(TRIM(mandal_id)) = LOWER(TRIM(%s))"
        return where_clause, [mandal_value]

    if profile.governance_level == "state":
        # State users should always see all registered children.
        return "", []

    if profile.district_name:
        where_clause = "district_id = %s"
        return where_clause, [profile.district_name]

    return "", []


def _format_date_columns(columns, rows):
    """Format date columns to show only date part (YYYY-MM-DD)."""
    # Find indices of date-related columns
    date_column_indices = []
    for i, col in enumerate(columns):
        if 'date' in col.lower():
            date_column_indices.append(i)
    
    if not date_column_indices:
        return rows
    
    formatted_rows = []
    for row in rows:
        row_list = list(row)
        for idx in date_column_indices:
            if row_list[idx] and isinstance(row_list[idx], str):
                # Extract just the date part (first 10 chars: YYYY-MM-DD)
                row_list[idx] = row_list[idx][:10]
        formatted_rows.append(tuple(row_list))
    
    return formatted_rows


class UserLoginView(LoginView):
    template_name = "core/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = RegisterForm()

    return render(request, "core/register.html", {"form": form})


@login_required
def dashboard_view(request):
    minimal_columns = []
    minimal_rows = []
    minimal_error = None
    delay_columns = []
    delay_rows = []
    delay_error = None
    bps_columns = []
    bps_rows = []
    bps_error = None
    registered_children_count = "-"
    governance_level = get_user_governance_level(request.user)
    show_child_delay_summary = governance_level == "aww"
    show_child_bps_summary = governance_level == "aww"

    # Get role-aware location filter for logged-in user
    where_clause, where_params = _get_location_filter_clause(request.user)

    try:
        db_settings = settings.CHILD_PROFILE_DB
        with psycopg2.connect(
            host=db_settings["HOST"],
            port=db_settings["PORT"],
            dbname=db_settings["NAME"],
            user=db_settings["USER"],
            password=db_settings["PASSWORD"],
            connect_timeout=5,
        ) as conn:
            with conn.cursor() as cursor:
                profile_columns, profile_rows, profile_error = _fetch_table_data(
                    cursor,
                    db_settings.get("TABLE", "child_profile"),
                    db_settings.get("LIMIT", 100),
                    where_clause=where_clause,
                    where_params=where_params,
                )
                if not profile_error:
                    registered_children_count = _fetch_table_count(
                        cursor,
                        db_settings.get("TABLE", "child_profile"),
                        distinct_column="child_id",
                        where_clause=where_clause,
                        where_params=where_params,
                    )
                minimal_columns, minimal_rows, minimal_error = _fetch_table_data(
                    cursor,
                    db_settings.get("MIN_TABLE", "child_profile_minimal"),
                    db_settings.get("LIMIT", 100),
                    where_clause=where_clause,
                    where_params=where_params,
                )
                if not minimal_error:
                    registered_children_count = _fetch_table_count(
                        cursor,
                        db_settings.get("MIN_TABLE", "child_profile_minimal"),
                        distinct_column="child_id",
                        where_clause=where_clause,
                        where_params=where_params,
                    )
                if show_child_delay_summary:
                    delay_columns, delay_rows, delay_error = _fetch_table_data(
                        cursor,
                        db_settings.get("DELAY_TABLE", "child_delay_summary"),
                        db_settings.get("LIMIT", 100),
                        where_clause=where_clause,
                        where_params=where_params,
                    )
                if show_child_bps_summary:
                    bps_columns, bps_rows, bps_error = _fetch_table_data(
                        cursor,
                        db_settings.get("BPS_TABLE", "child_bps_horizontal_latest"),
                        db_settings.get("LIMIT", 100),
                        where_clause=where_clause,
                        where_params=where_params,
                    )
    except Exception as exc:
        db_error = f"PostgreSQL read failed: {exc}"
        minimal_error = db_error
        if show_child_delay_summary:
            delay_error = db_error
        if show_child_bps_summary:
            bps_error = db_error

    context = {
        "full_name": request.user.first_name or request.user.username,
        "user_email": request.user.email,
        "governance_level": governance_level,
        "location_context": get_user_location_context(request.user),
        "stats": {
            "registered_children": registered_children_count,
        },
        "activities": [
            ("09:45", "Child ID #E-3021 marked for reassessment."),
            ("10:20", "Batch upload completed by Data Coordinator."),
            ("11:05", "Program report exported for weekly review."),
        ],
        "minimal_columns": minimal_columns,
        "minimal_rows": minimal_rows,
        "minimal_error": minimal_error,
        "show_child_delay_summary": show_child_delay_summary,
        "delay_columns": delay_columns,
        "delay_rows": delay_rows,
        "delay_error": delay_error,
        "show_child_bps_summary": show_child_bps_summary,
        "bps_columns": bps_columns,
        "bps_rows": bps_rows,
        "bps_error": bps_error,
    }
    return render(request, "core/dashboard.html", context)


def _split_schema_table(table_name):
    if "." in table_name:
        schema, table = table_name.split(".", 1)
        return schema, table
    return "public", table_name


def _fetch_table_data(cursor, table_name, limit, order_by=None, exclude_columns=None, where_clause="", where_params=None):
    table_schema, table_only = _split_schema_table(table_name)
    cursor.execute(
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = %s AND table_name = %s
        ORDER BY ordinal_position
        """,
        [table_schema, table_only],
    )
    columns = [row[0] for row in cursor.fetchall()]

    if not columns:
        return [], [], f'Table "{table_name}" was not found in PostgreSQL.'
    
    # Filter out excluded columns
    if exclude_columns is None:
        exclude_columns = []
    columns_to_keep = [col for col in columns if col not in exclude_columns]
    exclude_indices = [i for i, col in enumerate(columns) if col in exclude_columns]
    
    # Format column names for display
    formatted_columns = _format_column_names(columns_to_keep)

    # Check if table has district_id column for filtering
    has_district_id = "district_id" in columns
    
    # Build query with optional WHERE clause
    if where_clause and not has_district_id:
        # For tables without district_id, join with child_profile
        # Check if table has child_id column
        if "child_id" in columns:
            if order_by and order_by in columns:
                query = sql.SQL("SELECT {table}.* FROM {schema}.{table} JOIN {schema}.child_profile ON {table}.child_id = child_profile.child_id WHERE {where_clause} ORDER BY {order_by} LIMIT %s").format(
                    schema=sql.Identifier(table_schema),
                    table=sql.Identifier(table_only),
                    where_clause=sql.SQL(where_clause),
                    order_by=sql.Identifier(f"{table_only}.{order_by}" if "." not in order_by else order_by),
                )
            else:
                query = sql.SQL("SELECT {table}.* FROM {schema}.{table} JOIN {schema}.child_profile ON {table}.child_id = child_profile.child_id WHERE {where_clause} LIMIT %s").format(
                    schema=sql.Identifier(table_schema),
                    table=sql.Identifier(table_only),
                    where_clause=sql.SQL(where_clause),
                )
            params = (where_params or []) + [limit]
        else:
            # No child_id to join on, apply where clause directly (will likely fail but let DB handle it)
            if order_by and order_by in columns:
                query = sql.SQL("SELECT * FROM {}.{} WHERE {} ORDER BY {} LIMIT %s").format(
                    sql.Identifier(table_schema),
                    sql.Identifier(table_only),
                    sql.SQL(where_clause),
                    sql.Identifier(order_by),
                )
            else:
                query = sql.SQL("SELECT * FROM {}.{} WHERE {} LIMIT %s").format(
                    sql.Identifier(table_schema),
                    sql.Identifier(table_only),
                    sql.SQL(where_clause),
                )
            params = (where_params or []) + [limit]
    elif where_clause and has_district_id:
        # Table has district_id, apply filter directly
        if order_by and order_by in columns:
            query = sql.SQL("SELECT * FROM {}.{} WHERE {} ORDER BY {} LIMIT %s").format(
                sql.Identifier(table_schema),
                sql.Identifier(table_only),
                sql.SQL(where_clause),
                sql.Identifier(order_by),
            )
        else:
            query = sql.SQL("SELECT * FROM {}.{} WHERE {} LIMIT %s").format(
                sql.Identifier(table_schema),
                sql.Identifier(table_only),
                sql.SQL(where_clause),
            )
        params = (where_params or []) + [limit]
    else:
        if order_by and order_by in columns:
            query = sql.SQL("SELECT * FROM {}.{} ORDER BY {} LIMIT %s").format(
                sql.Identifier(table_schema),
                sql.Identifier(table_only),
                sql.Identifier(order_by),
            )
        else:
            query = sql.SQL("SELECT * FROM {}.{} LIMIT %s").format(
                sql.Identifier(table_schema),
                sql.Identifier(table_only),
            )
        params = [limit]
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    # Remove excluded columns from rows
    if exclude_indices:
        filtered_rows = []
        for row in rows:
            row_list = list(row)
            filtered_row = tuple(val for i, val in enumerate(row_list) if i not in exclude_indices)
            filtered_rows.append(filtered_row)
        rows = filtered_rows
    # Format date columns
    formatted_rows = _format_date_columns(formatted_columns, rows)
    return formatted_columns, formatted_rows, None


def _fetch_table_count(cursor, table_name, distinct_column=None, where_clause="", where_params=None):
    table_schema, table_only = _split_schema_table(table_name)
    
    # Check if table has district_id column
    cursor.execute(
        """
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.columns
            WHERE table_schema = %s
              AND table_name = %s
              AND column_name = 'district_id'
        )
        """,
        [table_schema, table_only],
    )
    has_district_id = cursor.fetchone()[0]
    
    if distinct_column:
        cursor.execute(
            """
            SELECT EXISTS (
                SELECT 1
                FROM information_schema.columns
                WHERE table_schema = %s
                  AND table_name = %s
                  AND column_name = %s
            )
            """,
            [table_schema, table_only, distinct_column],
        )
        has_distinct_column = cursor.fetchone()[0]
        
        if has_distinct_column:
            # Has distinct column
            if where_clause and not has_district_id:
                # No district_id, need to join with child_profile
                cursor.execute(
                    """
                    SELECT EXISTS (
                        SELECT 1
                        FROM information_schema.columns
                        WHERE table_schema = %s
                          AND table_name = %s
                          AND column_name = 'child_id'
                    )
                    """,
                    [table_schema, table_only],
                )
                has_child_id = cursor.fetchone()[0]
                
                if has_child_id:
                    query = sql.SQL("SELECT COUNT(DISTINCT {table}.{distinct}) FROM {schema}.{table} JOIN {schema}.child_profile ON {table}.child_id = child_profile.child_id WHERE {where_clause}").format(
                        schema=sql.Identifier(table_schema),
                        table=sql.Identifier(table_only),
                        distinct=sql.Identifier(distinct_column),
                        where_clause=sql.SQL(where_clause),
                    )
                    cursor.execute(query, where_params or [])
                else:
                    # Can't join, just count
                    query = sql.SQL("SELECT COUNT(DISTINCT {}) FROM {}.{}").format(
                        sql.Identifier(distinct_column),
                        sql.Identifier(table_schema),
                        sql.Identifier(table_only),
                    )
                    cursor.execute(query)
            elif where_clause and has_district_id:
                # Has district_id, apply filter directly
                query = sql.SQL("SELECT COUNT(DISTINCT {}) FROM {}.{} WHERE {}").format(
                    sql.Identifier(distinct_column),
                    sql.Identifier(table_schema),
                    sql.Identifier(table_only),
                    sql.SQL(where_clause),
                )
                cursor.execute(query, where_params or [])
            else:
                # No where clause
                query = sql.SQL("SELECT COUNT(DISTINCT {}) FROM {}.{}").format(
                    sql.Identifier(distinct_column),
                    sql.Identifier(table_schema),
                    sql.Identifier(table_only),
                )
                cursor.execute(query)
        else:
            # No distinct column, count all rows
            if where_clause and not has_district_id:
                # No district_id, need to join with child_profile
                cursor.execute(
                    """
                    SELECT EXISTS (
                        SELECT 1
                        FROM information_schema.columns
                        WHERE table_schema = %s
                          AND table_name = %s
                          AND column_name = 'child_id'
                    )
                    """,
                    [table_schema, table_only],
                )
                has_child_id = cursor.fetchone()[0]
                
                if has_child_id:
                    query = sql.SQL("SELECT COUNT(*) FROM {schema}.{table} JOIN {schema}.child_profile ON {table}.child_id = child_profile.child_id WHERE {where_clause}").format(
                        schema=sql.Identifier(table_schema),
                        table=sql.Identifier(table_only),
                        where_clause=sql.SQL(where_clause),
                    )
                    cursor.execute(query, where_params or [])
                else:
                    # Can't join, just count
                    query = sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                        sql.Identifier(table_schema),
                        sql.Identifier(table_only),
                    )
                    cursor.execute(query)
            elif where_clause and has_district_id:
                # Has district_id, apply filter directly
                query = sql.SQL("SELECT COUNT(*) FROM {}.{} WHERE {}").format(
                    sql.Identifier(table_schema),
                    sql.Identifier(table_only),
                    sql.SQL(where_clause),
                )
                cursor.execute(query, where_params or [])
            else:
                # No where clause
                query = sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                    sql.Identifier(table_schema),
                    sql.Identifier(table_only),
                )
                cursor.execute(query)
    else:
        # No distinct column specified
        if where_clause and not has_district_id:
            # No district_id, need to join with child_profile
            cursor.execute(
                """
                SELECT EXISTS (
                    SELECT 1
                    FROM information_schema.columns
                    WHERE table_schema = %s
                      AND table_name = %s
                      AND column_name = 'child_id'
                )
                """,
                [table_schema, table_only],
            )
            has_child_id = cursor.fetchone()[0]
            
            if has_child_id:
                query = sql.SQL("SELECT COUNT(*) FROM {schema}.{table} JOIN {schema}.child_profile ON {table}.child_id = child_profile.child_id WHERE {where_clause}").format(
                    schema=sql.Identifier(table_schema),
                    table=sql.Identifier(table_only),
                    where_clause=sql.SQL(where_clause),
                )
                cursor.execute(query, where_params or [])
            else:
                # Can't join, just count
                query = sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                    sql.Identifier(table_schema),
                    sql.Identifier(table_only),
                )
                cursor.execute(query)
        elif where_clause and has_district_id:
            # Has district_id, apply filter directly
            query = sql.SQL("SELECT COUNT(*) FROM {}.{} WHERE {}").format(
                sql.Identifier(table_schema),
                sql.Identifier(table_only),
                sql.SQL(where_clause),
            )
            cursor.execute(query, where_params or [])
        else:
            # No where clause
            query = sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                sql.Identifier(table_schema),
                sql.Identifier(table_only),
            )
            cursor.execute(query)
    
    return cursor.fetchone()[0]
