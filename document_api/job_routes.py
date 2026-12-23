import sqlite3
from typing import Annotated
from uuid import uuid4

from fastapi import (
    APIRouter,
    Header,
    HTTPException,
    Path,
    Request,
    Response,
)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .job_models import SummaryJob
from .job_schemas import (
    JobRead,
    Submission,
    SummaryRequest,
)
from .library_routes import SessionDep
from .schemas import ErrorResponse
from .task_queue import dispatch_job


JobId = Annotated[
    str,
    Path(pattern=r"^[0-9a-f]{32}$"),
]

RequestKey = Annotated[
    str,
    Header(
        alias="Idempotency-Key",
        min_length=1,
        max_length=100,
        pattern=r"^[A-Za-z0-9:_-]+$",
    ),
]


router = APIRouter(
    prefix="/api/v1/summary-jobs",
    tags=["summary-jobs"],
    responses={
        code: {"model": ErrorResponse}
        for code in (404, 409, 422, 500)
    },
)


async def require_job(
    session,
    job_id,
):
    job = await session.get(
        SummaryJob,
        job_id,
    )

    if job is None:
        raise HTTPException(
            404,
            detail={
                "code": "job_not_found",
                "message": "任务不存在",
            },
        )

    return job


@router.post(
    "",
    status_code=202,
    response_model=Submission,
)
async def submit_job(
    body: SummaryRequest,
    request_key: RequestKey,
    session: SessionDep,
    request: Request,
    response: Response,
):
    job = SummaryJob(
        id=uuid4().hex,
        request_key=request_key,
        input_text=body.text,
        max_chars=body.max_chars,
        status="pending",
        result=None,
        error_code=None,
    )

    try:
        async with session.begin():
            session.add(job)
            await session.flush()

    except IntegrityError as exc:
        if (
            getattr(
                exc.orig,
                "sqlite_errorcode",
                None,
            )
            != sqlite3.SQLITE_CONSTRAINT_UNIQUE
        ):
            raise

        # 先前的失败事务已退出并回滚。
        async with session.begin():
            job = (
                await session.scalars(
                    select(SummaryJob)
                    .where(
                        SummaryJob.request_key
                        == request_key
                    )
                )
            ).one()

            if (
                job.input_text != body.text
                or job.max_chars != body.max_chars
            ):
                raise HTTPException(
                    409,
                    detail={
                        "code": "idempotency_conflict",
                        "message": (
                            "相同幂等键对应了不同输入"
                        ),
                    },
                ) from exc

    view = JobRead.model_validate(job)

    outcome = await dispatch_job(
        request.app.state.task_queue,
        view.id,
        view.status,
    )

    response.headers["Location"] = (
        f"/api/v1/summary-jobs/{view.id}"
    )

    return Submission(
        job=view,
        dispatch=outcome,
    )


@router.get(
    "/{job_id}",
    response_model=JobRead,
)
async def read_job(
    job_id: JobId,
    session: SessionDep,
):
    job = await require_job(
        session,
        job_id,
    )

    return JobRead.model_validate(job)


@router.post(
    "/{job_id}/dispatch",
    status_code=202,
    response_model=Submission,
)
async def redispatch_job(
    job_id: JobId,
    session: SessionDep,
    request: Request,
):
    async with session.begin():
        job = await require_job(
            session,
            job_id,
        )

        view = JobRead.model_validate(job)

    outcome = await dispatch_job(
        request.app.state.task_queue,
        view.id,
        view.status,
    )

    return Submission(
        job=view,
        dispatch=outcome,
    )