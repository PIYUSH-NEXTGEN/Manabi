"""Project submission visibility (§7.4): only verified rows are public.

- Anonymous visitors and other users see only `verified` projects, everywhere
  (problem detail, counts, stats, chat context, public profiles).
- The owner and admins see a row in every status.
- Owner/admin-only fields in ProjectOut never appear for anyone else.
"""

from sqlalchemy import func, select

from app.config import get_settings
from app.models import Project, User, VERIFICATION_VERIFIED


def admin_usernames() -> set[str]:
    """Legacy username allowlist, used only when no admin ids are configured."""
    raw = get_settings().ADMIN_GITHUB_USERNAMES
    return {name.strip().lower() for name in raw.split(",") if name.strip()}


def admin_github_ids() -> set[int]:
    """ADMIN_GITHUB_IDS parsed as positive integers; malformed entries ignored."""
    raw = get_settings().ADMIN_GITHUB_IDS
    ids: set[int] = set()
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit() and int(part) > 0:
            ids.add(int(part))
    return ids


def internal_user_ids(db) -> set[int]:
    """Database ids of configured admins, for excluding staff from analytics.

    Numeric GitHub ids win whenever configured. The username list is only a
    development fallback, matching ``is_admin``. Anonymous staff devices cannot
    be identified and stay in the counts.
    """
    ids = admin_github_ids()
    if ids:
        stmt = select(User.id).where(User.github_id.in_(ids))
        return set(db.scalars(stmt).all())
    if get_settings().APP_ENV == "production":
        return set()
    usernames = admin_usernames()
    if not usernames:
        return set()
    stmt = select(User.id).where(func.lower(User.username).in_(usernames))
    return set(db.scalars(stmt).all())


def is_admin(user: User | None) -> bool:
    """Authoritative admin check.

    Numeric GitHub ids are immutable, so the id allowlist wins whenever it is
    configured. The username list is only a local-development and legacy
    fallback: production never consults it, so a missing id allowlist locks
    admin access out rather than letting a renamed login back in.
    """
    if user is None:
        return False
    admin_ids = admin_github_ids()
    if admin_ids:
        return user.github_id in admin_ids
    if get_settings().APP_ENV == "production":
        return False
    return bool(user.username) and user.username.lower() in admin_usernames()


def is_owner_or_admin(project: Project, user: User | None) -> bool:
    """The single ownership rule: edit/remove rights and private fields."""
    return user is not None and (user.id == project.user_id or is_admin(user))


def can_view_project(project: Project, user: User | None) -> bool:
    """Verified rows are public; owners and admins see every row."""
    if project.verification_status == VERIFICATION_VERIFIED:
        return True
    return is_owner_or_admin(project, user)


def filter_visible(projects: list[Project], user: User | None) -> list[Project]:
    return [p for p in projects if can_view_project(p, user)]
