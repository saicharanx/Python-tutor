
import uuid

from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Integer,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    Uuid,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column

from database import Base


# --------------------------------------------------
# 1. STUDENTS TABLE
# --------------------------------------------------

class Student(Base):
    __tablename__ = "students"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    email: Mapped[str] = mapped_column(
        String(320),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# --------------------------------------------------
# 2. SESSIONS TABLE
# --------------------------------------------------

class StudentSession(Base):
    __tablename__ = "sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    token_hash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        nullable=False
    )

    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# --------------------------------------------------
# 3. API KEYS TABLE
# --------------------------------------------------

class ApiKey(Base):
    __tablename__ = "api_keys"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    encrypted_key: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


# --------------------------------------------------
# 4. PROGRESS TABLE
# --------------------------------------------------

class Progress(Base):
    __tablename__ = "progress"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    modules_passed: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    total_modules: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False
    )

    progress_percentage: Mapped[float] = mapped_column(
        Float,
        default=0,
        nullable=False
    )

    current_module: Mapped[str] = mapped_column(
        String(30),
        default="Module 1",
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "modules_passed >= 0 AND modules_passed <= total_modules",
            name="valid_modules_passed"
        ),
        CheckConstraint(
            "total_modules > 0",
            name="positive_total_modules"
        ),
    )


# --------------------------------------------------
# 5. NOTES TABLE
# --------------------------------------------------

class Note(Base):
    __tablename__ = "notes"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    module_name: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    topic: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "char_length(content) <= 10000",
            name="notes_content_max_length"
        ),
    )


# --------------------------------------------------
# 6. QUIZ AND EXAM RESULTS TABLE
# --------------------------------------------------

class QuizResult(Base):
    __tablename__ = "quiz_results"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    attempt_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    module_id: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    score: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    total: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    band: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    level: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    attempted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "attempt_type IN ('quiz', 'exam', 'checkpoint')",
            name="valid_attempt_type"
        ),
        CheckConstraint(
            "score >= 0 AND score <= total AND total > 0",
            name="valid_result_score"
        ),
        CheckConstraint(
           """
            (
                attempt_type = 'quiz'
                AND level IS NOT NULL
                AND level IN ('easy', 'medium', 'hard')
                AND band IS NULL
            )
            OR
            (
                attempt_type IN ('exam', 'checkpoint')
                AND band IS NOT NULL
                AND band IN ('can_improve', 'good', 'excellent')
                AND level IS NULL
            )
            """,
            name="valid_result_details"
        ),
    )
