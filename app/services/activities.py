from __future__ import annotations

from collections import deque
from typing import Set

from sqlalchemy.orm import Session

from app.models import Activity


def get_activity_descendant_ids(db: Session, root_id: int) -> Set[int]:
    """Возвращает множество id для указанной активности и всех её потомков.
    Обходим дерево без рекурсии (BFS), чтобы не упираться в глубину стека.
    В данных максимум 3 уровня вложенности (это ограничено схемой), так что глубоко не уйдём.
    """
    ids: set[int] = set()
    queue: deque[int] = deque([root_id])

    while queue:
        current_id = queue.popleft()
        if current_id in ids:
            continue
        ids.add(current_id)
        children = (
            db.query(Activity.id)
            .filter(Activity.parent_id == current_id)
            .all()
        )
        queue.extend([cid for (cid,) in children])
    return ids
