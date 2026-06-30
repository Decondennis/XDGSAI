# GSAI Architecture Notes

This scaffold separates concerns so historical research, AI workflows, and live execution can evolve independently.

- FastAPI in `app/` provides a stable service boundary.
- SQLAlchemy models and Alembic migrations keep persistence explicit and versioned.
- Feature directories outside `app/` reserve clear seams for future strategy, execution, and ML components.
- Tests start with application boot and metadata validation to keep early changes safe.
