from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, ValidationError, model_validator


# Enum でクルーの階級を5つに限定する
class Rank(Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


# クルー1人分のモデル。SpaceMission の中で使われる (ネスト)
class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: Rank
    age: int = Field(ge=18, le=80)
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = True


# ミッション全体のモデル。クルーのリストを持つ
class SpaceMission(BaseModel):
    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(ge=1, le=3650)
    # ネスト: CrewMember のリスト。中のクルーも1人ずつ自動でチェックされ、
    # 1人でも違反があればミッション全体が ValidationError になる。
    # リストに付けた min_length / max_length は人数の制約になる
    crew: list[CrewMember] = Field(min_length=1, max_length=12)
    mission_status: str = "planned"
    budget_millions: float = Field(ge=1.0, le=10000.0)

    # クルー全員とミッションの情報を組み合わせたルールなので、
    # 全フィールドのチェック後 (mode="after") にモデル全体を調べる
    @model_validator(mode="after")
    def check_rules(self) -> "SpaceMission":
        if not self.mission_id.startswith("M"):
            raise ValueError("Mission ID must start with 'M'")

        # Commander か Captain の人だけを集める (リスト内包表記)
        leaders = [
            member for member in self.crew
            if member.rank in (Rank.COMMANDER, Rank.CAPTAIN)
        ]
        # リストが空 = リーダーが1人もいない
        if not leaders:
            raise ValueError(
                "Mission must have at least one Commander or Captain"
            )

        # 経験5年以上の人を集め、長期ミッションなら半分以上いるか確認する
        experienced = [
            member for member in self.crew
            if member.years_experience >= 5
        ]
        if (self.duration_days > 365
                and len(experienced) < len(self.crew) / 2):
            raise ValueError(
                "Long missions need at least 50% experienced crew (5+ years)"
            )

        # 1人でも is_active が False ならエラー
        for member in self.crew:
            if not member.is_active:
                raise ValueError("All crew members must be active")
        # 全部のルールを通ったら、検証済みのモデル自身を返す
        return self


def main() -> None:
    print("Space Mission Crew Validation")
    print("=" * 41)

    # 正しいデータ: Commander がいて、900日の長期ミッションでも
    # 3人中2人が経験5年以上なのでルールを満たす
    try:
        # クルーを先に作る。違反があれば、この時点でエラーになる
        sarah = CrewMember(
            member_id="CM001",
            name="Sarah Connor",
            rank=Rank.COMMANDER,
            age=45,
            specialization="Mission Command",
            years_experience=20,
        )
        john = CrewMember(
            member_id="CM002",
            name="John Smith",
            rank=Rank.LIEUTENANT,
            age=35,
            specialization="Navigation",
            years_experience=10,
        )
        alice = CrewMember(
            member_id="CM003",
            name="Alice Johnson",
            rank=Rank.OFFICER,
            age=28,
            specialization="Engineering",
            years_experience=3,
        )
        mission = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime(2024, 6, 1, 9, 0),
            duration_days=900,
            crew=[sarah, john, alice],
            budget_millions=2500.0,
        )
        print("Valid mission created:")
        print(f"Mission: {mission.mission_name}")
        print(f"ID: {mission.mission_id}")
        print(f"Destination: {mission.destination}")
        print(f"Duration: {mission.duration_days} days")
        print(f"Budget: ${mission.budget_millions}M")
        print(f"Crew size: {len(mission.crew)}")
        print("Crew members:")
        # ネストしたモデルの値は mission.crew[0].name のようにたどれる
        for member in mission.crew:
            print(
                f"- {member.name} ({member.rank.value})"
                f" - {member.specialization}"
            )
    except ValidationError as e:
        print(f"Unexpected error: {e}")

    print("=" * 41)

    # 不正なデータ: cadet しかいないので、リーダーのルールに違反する
    try:
        bob = CrewMember(
            member_id="CM004",
            name="Bob Brown",
            rank=Rank.CADET,
            age=22,
            specialization="Research",
            years_experience=1,
        )
        SpaceMission(
            mission_id="M2024_MOON",
            mission_name="Moon Survey",
            destination="Moon",
            launch_date=datetime(2024, 9, 1, 9, 0),
            duration_days=30,
            crew=[bob],
            budget_millions=500.0,
        )
    except ValidationError as e:
        print("Expected validation error:")
        # 自分で raise したエラーの msg には "Value error, " が付くので取り除く
        for error in e.errors():
            print(error["msg"].removeprefix("Value error, "))


if __name__ == "__main__":
    main()
