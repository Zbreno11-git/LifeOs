# As fontes do painel

Servidas pelo próprio painel (sem CDN, D77). Baixadas em 2026-12-03 do repositório oficial do Google
Fonts (`github.com/google/fonts`), **sem modificação** (só o arquivo da Saira foi renomeado, sem os
colchetes). Licença: SIL Open Font License 1.1, nenhuma com "Reserved Font Name"; o texto de cada uma
está ao lado.

| Arquivo | Origem (`ofl/…`, commit da pasta) | sha256 |
|---|---|---|
| `Saira-wdth-wght.ttf` | `saira/Saira[wdth,wght].ttf`, `de113c57` | `9d050fc5a01c85f74c4257c207d50b55d1e40c37308c642f974a2c5003231dde` |
| `AtkinsonHyperlegible-Regular.ttf` | `atkinsonhyperlegible/`, `5e5a3e04` | `7fb917c89019896d0b52ee84b7cbb3304c18cb90b19a62f5e32712bd23e97669` |
| `AtkinsonHyperlegible-Bold.ttf` | `atkinsonhyperlegible/`, `5e5a3e04` | `5a3b0c8cc8ca545155150b4512a1fa248298df121c50d6557e651e61fbdab92f` |

`tests/test_painel_servidor.py` confere os sha256 e que cada fonte tem a licença ao lado.
