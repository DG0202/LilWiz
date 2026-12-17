# Lil Wiz Adventure

Jogo de plataforma em PyGame com três fases, cenários sazonais e novos monstros.

## Como executar

```bash
pip install -r requirements.txt
python main.py
```

## Controles

| Ação | Teclas |
|---|---|
| Mover | ← → ou A D |
| Correr | SHIFT |
| Pular | ESPAÇO / ↑ / W |
| Lançar magia (após pegar o cogumelo) | X / Z / CTRL |
| Agachar | ↓ / S |
| Pausar | ESC / P |
| Tela cheia | F11 |

## Fases

O jogo possui no máximo três fases. A primeira usa o cenário original; a segunda usa Autumn Forest; a terceira usa Winter World. As fases sazonais combinam monstros do Sprite Pack 5 com elementos visuais dos Seasonal Tilesets. Entre na casa ao final de cada fase para avançar.

## Regras

- Pise nos inimigos ou acerte-os com orbes mágicos.
- Bata nos blocos `?` para ganhar gemas ou o cogumelo.
- A placa marca o checkpoint.
- Cair na água ou na lava custa uma vida.
