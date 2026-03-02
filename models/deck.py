from __future__ import annotations

from dataclasses import dataclass, field

from models.card import Card


@dataclass
class Deck:
    id: str
    name: str
    folder_path: str = ""
    cards: list[Card] = field(default_factory=list)

    def add_card(self, card: Card) -> None:
        self.cards.append(card)

    def remove_card(self, card_id: str) -> None:
        self.cards = [c for c in self.cards if c.id != card_id]

    def get_card(self, card_id: str) -> Card | None:
        return next((c for c in self.cards if c.id == card_id), None)
