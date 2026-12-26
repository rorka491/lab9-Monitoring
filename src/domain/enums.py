import enum


class OrderStatus(enum.StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"