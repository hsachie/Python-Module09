from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, ValidationError, model_validator


# Enum で接触の種類を4つに限定する。これ以外の値はエラーになる
class ContactType(Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(ge=0.0, le=10.0)
    duration_minutes: int = Field(ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    # Optional[str] は「str か None」を許す型。default=None があるので
    # 省略もできる (省略すると None が入る)
    message_received: Optional[str] = Field(default=None, max_length=500)
    is_verified: bool = False

    # 複数のフィールドを組み合わせたルールは Field では書けないので、
    # モデル全体を見られる model_validator に書く。
    # mode="after": 各フィールドのチェックが全部通った後に実行される
    @model_validator(mode="after")
    def check_rules(self) -> "AlienContact":
        # ValueError を raise すると、Pydantic が ValidationError に
        # 変換してくれる (TypeError などは変換されないので ValueError を使う)
        if not self.contact_id.startswith("AC"):
            raise ValueError("Contact ID must start with 'AC'")
        if (self.contact_type == ContactType.PHYSICAL
                and not self.is_verified):
            raise ValueError("Physical contact reports must be verified")
        if (self.contact_type == ContactType.TELEPATHIC
                and self.witness_count < 3):
            raise ValueError(
                "Telepathic contact requires at least 3 witnesses"
            )
        # not self.message_received: None と空文字 "" のどちらも「なし」と判定
        if self.signal_strength > 7.0 and not self.message_received:
            raise ValueError(
                "Strong signals (> 7.0) should include received messages"
            )
        # 全部のルールを通ったら、検証済みのモデル自身を返す
        return self


def main() -> None:
    print("Alien Contact Log Validation")
    print("=" * 38)

    # 正しいデータ: 信号が 7.0 を超えるが、メッセージがあるので OK
    try:
        contact = AlienContact(
            contact_id="AC_2024_001",
            timestamp=datetime(2024, 1, 15, 22, 30),
            location="Area 51, Nevada",
            contact_type=ContactType.RADIO,
            signal_strength=8.5,
            duration_minutes=45,
            witness_count=5,
            message_received="Greetings from Zeta Reticuli",
        )
        print("Valid contact report:")
        print(f"ID: {contact.contact_id}")
        # .value で Enum の中身の文字列 ("radio") を取り出す
        print(f"Type: {contact.contact_type.value}")
        print(f"Location: {contact.location}")
        print(f"Signal: {contact.signal_strength}/10")
        print(f"Duration: {contact.duration_minutes} minutes")
        print(f"Witnesses: {contact.witness_count}")
        print(f"Message: '{contact.message_received}'")
    except ValidationError as e:
        print(f"Unexpected error: {e}")

    print("=" * 38)

    # 不正なデータ: テレパシーなのに目撃者が1人しかいない
    try:
        AlienContact(
            contact_id="AC_2024_002",
            timestamp=datetime(2024, 1, 16, 3, 0),
            location="Roswell, New Mexico",
            contact_type=ContactType.TELEPATHIC,
            signal_strength=5.0,
            duration_minutes=10,
            witness_count=1,
        )
    except ValidationError as e:
        print("Expected validation error:")
        # 自分で raise したエラーの msg には "Value error, " が付くので取り除く
        for error in e.errors():
            print(error["msg"].removeprefix("Value error, "))


if __name__ == "__main__":
    main()
