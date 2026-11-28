from dataclasses import dataclass


@dataclass(frozen=True)
class LivroDevolvido:
    livro_id: int
