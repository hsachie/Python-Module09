from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ValidationError


# BaseModel を継承すると、値を渡したときに型と Field の条件が
# 自動でチェックされる。違反があれば ValidationError になる
class SpaceStation(BaseModel):
    # Field で制約を付ける: min_length / max_length は文字数、
    # ge は「以上」(greater or equal)、le は「以下」(less or equal)
    station_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=1, max_length=50)
    crew_size: int = Field(ge=1, le=20)
    power_level: float = Field(ge=0.0, le=100.0)
    oxygen_level: float = Field(ge=0.0, le=100.0)
    # datetime 型。"2024-01-15T10:30:00" のような文字列を渡しても、
    # Pydantic が datetime オブジェクトに自動で変換する
    last_maintenance: datetime
    # 値を渡さなければ、デフォルト値の True が入る
    is_operational: bool = True
    # Optional[str] は「str か None」を許す型。省略できるのは
    # default=None があるから (省略すると None が入る)
    notes: Optional[str] = Field(default=None, max_length=200)


def main() -> None:
    print("Space Station Data Validation")
    print("=" * 40)

    # 正しいデータ: すべてのチェックを通り、インスタンスが作られる
    try:
        station = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=6,
            power_level=85.5,
            oxygen_level=92.3,
            # datetime オブジェクト (2024年1月15日 10時30分)
            last_maintenance=datetime(2024, 1, 15, 10, 30),
        )
        status = "Operational" if station.is_operational else "Offline"
        print("Valid station created:")
        print(f"ID: {station.station_id}")
        print(f"Name: {station.name}")
        print(f"Crew: {station.crew_size} people")
        print(f"Power: {station.power_level}%")
        print(f"Oxygen: {station.oxygen_level}%")
        print(f"Status: {status}")
    except ValidationError as e:
        print(f"Unexpected error: {e}")

    print("=" * 40)

    # 不正なデータ: crew_size が 20 を超えるので ValidationError になる
    try:
        SpaceStation(
            station_id="ISS002",
            name="Broken Station",
            crew_size=50,
            power_level=50.0,
            oxygen_level=50.0,
            last_maintenance=datetime(2024, 1, 15, 10, 30),
        )
    except ValidationError as e:
        print("Expected validation error:")
        # e.errors() は違反ごとの情報のリスト。"msg" に理由の文が入っている
        for error in e.errors():
            print(error["msg"])


if __name__ == "__main__":
    main()
