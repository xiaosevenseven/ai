from alembic import op
import sqlalchemy as sa


revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "summary_jobs",

        sa.Column(
            "id",
            sa.String(32),
            primary_key=True,
        ),

        sa.Column(
            "request_key",
            sa.String(100),
            nullable=False,
        ),

        sa.Column(
            "input_text",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "max_chars",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "status",
            sa.String(20),
            nullable=False,
        ),

        sa.Column(
            "result",
            sa.Text(),
            nullable=True,
        ),

        sa.Column(
            "error_code",
            sa.String(50),
            nullable=True,
        ),

        sa.UniqueConstraint(
            "request_key",
            name="uq_job_request_key",
        ),

        sa.CheckConstraint(
            "status IN ('pending','succeeded','failed')",
            name="ck_job_status",
        ),

        sa.CheckConstraint(
            "max_chars BETWEEN 20 AND 500",
            name="ck_job_max_chars",
        ),

        sa.CheckConstraint(
            "length(input_text) BETWEEN 1 AND 20000",
            name="ck_job_input",
        ),
    )


def downgrade():
    op.drop_table("summary_jobs")