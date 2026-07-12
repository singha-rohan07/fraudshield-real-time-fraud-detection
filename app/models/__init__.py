# import all models here so Base.metadata sees them (needed for
# create_all() and for alembic autogenerate, if you add it later)
from app.models.transaction import Transaction    # noqa
from app.models.user_profile import UserProfile   # noqa