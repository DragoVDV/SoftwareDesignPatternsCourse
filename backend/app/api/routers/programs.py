"""My training programs."""

from fastapi import APIRouter, Response, status

from app.api.deps import CurrentUser, Services
from app.schemas.common import ErrorResponse
from app.schemas.program import ProgramIn, ProgramOut, ProgramSummaryOut

router = APIRouter(prefix="/programs", tags=["programs"])


@router.get("", summary="My programs")
def list_programs(user: CurrentUser, services: Services) -> list[ProgramSummaryOut]:
    programs = services.programs.list_programs(user)
    return [ProgramSummaryOut.model_validate(program) for program in programs]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Create a program manually (validated by TrainingProgramBuilder)",
    responses={422: {"model": ErrorResponse}},
)
def create_program(data: ProgramIn, user: CurrentUser, services: Services) -> ProgramOut:
    return ProgramOut.model_validate(services.programs.create_program(user, data))


@router.post(
    "/generate",
    status_code=status.HTTP_201_CREATED,
    summary="Generate a 4-week program from my profile (ProgramGenerator)",
    responses={400: {"model": ErrorResponse, "description": "Profile is not filled in"}},
)
def generate_program(user: CurrentUser, services: Services) -> ProgramOut:
    return ProgramOut.model_validate(services.programs.generate_program(user))


@router.get(
    "/{program_id}", summary="Program with schedule", responses={404: {"model": ErrorResponse}}
)
def get_program(program_id: int, user: CurrentUser, services: Services) -> ProgramOut:
    return ProgramOut.model_validate(services.programs.get_program(user, program_id))


@router.delete(
    "/{program_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete program",
    responses={404: {"model": ErrorResponse}},
)
def delete_program(program_id: int, user: CurrentUser, services: Services) -> Response:
    services.programs.delete_program(user, program_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
