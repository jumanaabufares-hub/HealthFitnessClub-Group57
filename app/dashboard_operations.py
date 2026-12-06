
# Member dashboard operations

from sqlalchemy import text
from database import engine


# Create the database view for member dashboards
def create_member_dashboard_view():

    with engine.begin() as connection:

        connection.execute(text("""
            CREATE OR REPLACE VIEW member_dashboard AS

            SELECT
                m.member_id,

                -- Get the latest health measurements
                (
                    SELECT hm.height
                    FROM health_metrics hm
                    WHERE hm.member_id = m.member_id
                    ORDER BY hm.recorded_date DESC
                    LIMIT 1
                ) AS latest_height,

                (
                    SELECT hm.weight
                    FROM health_metrics hm
                    WHERE hm.member_id = m.member_id
                    ORDER BY hm.recorded_date DESC
                    LIMIT 1
                ) AS latest_weight,

                (
                    SELECT hm.heart_rate
                    FROM health_metrics hm
                    WHERE hm.member_id = m.member_id
                    ORDER BY hm.recorded_date DESC
                    LIMIT 1
                ) AS latest_heart_rate,

                -- Count goals that are still in progress
                (
                    SELECT COUNT(*)
                    FROM fitness_goals fg
                    WHERE fg.member_id = m.member_id
                    AND fg.goal_status = 'In Progress'
                ) AS active_goals_count,

                -- Count group classes the member has attended
                (
                    SELECT COUNT(*)
                    FROM class_registrations cr
                    JOIN group_classes gc
                        ON gc.class_id = cr.class_id
                    WHERE cr.member_id = m.member_id
                    AND gc.end_time < CURRENT_TIMESTAMP
                ) AS past_class_count,

                -- Count upcoming personal training sessions
                (
                    SELECT COUNT(*)
                    FROM pt_sessions ps
                    WHERE ps.member_id = m.member_id
                    AND ps.start_time > CURRENT_TIMESTAMP
                ) AS upcoming_pt_sessions_count,

                -- Count upcoming registered group classes
                (
                    SELECT COUNT(*)
                    FROM class_registrations cr
                    JOIN group_classes gc
                        ON gc.class_id = cr.class_id
                    WHERE cr.member_id = m.member_id
                    AND gc.start_time > CURRENT_TIMESTAMP
                ) AS upcoming_group_classes_count

            FROM members m;
        """))

    print("Member dashboard view created successfully!")


# Get the dashboard summary for one member
def get_member_dashboard(member_id):

    with engine.connect() as connection:

        # Get the member's dashboard information
        result = connection.execute(
            text("""
                SELECT *
                FROM member_dashboard
                WHERE member_id = :member_id
            """),
            {"member_id": member_id}
        )

        dashboard = result.mappings().first()

        # Check whether the member exists
        if dashboard is None:
            print("Dashboard not found: member does not exist")
            return None

        return dict(dashboard)


# Get upcoming PT sessions and group classes for a member
def get_upcoming_sessions(member_id):

    with engine.connect() as connection:

        # Get upcoming personal training sessions and group classes
        result = connection.execute(
            text("""
                SELECT
                    'Personal Training' AS session_type,
                    ps.pt_session_id AS session_id,
                    'Personal Training Session' AS session_name,
                    ps.start_time,
                    ps.end_time,
                    ps.room_id
                FROM pt_sessions ps
                WHERE ps.member_id = :member_id
                AND ps.start_time > CURRENT_TIMESTAMP

                UNION ALL

                SELECT
                    'Group Class' AS session_type,
                    gc.class_id AS session_id,
                    gc.class_name AS session_name,
                    gc.start_time,
                    gc.end_time,
                    gc.room_id
                FROM class_registrations cr
                JOIN group_classes gc
                    ON gc.class_id = cr.class_id
                WHERE cr.member_id = :member_id
                AND gc.start_time > CURRENT_TIMESTAMP

                ORDER BY start_time
            """),
            {"member_id": member_id}
        )

        return [dict(row) for row in result.mappings().all()]
