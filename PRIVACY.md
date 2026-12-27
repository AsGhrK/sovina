# Privacidade (LGPD) / Privacy

Não é parecer jurídico.

Os registros do Claude Code (`~/.claude/projects`) guardam conversas, código e saídas de comandos em texto puro, e podem conter dados pessoais. O `panel.py`:

- roda só no seu computador e não envia nada a ninguém, nem ao autor;
- usa apenas data, identificador da mensagem, modelo, números de uso e nomes de ferramentas (finalidade e minimização, art. 6º, I a III);
- não copia texto de conversa, entrada de ferramenta, caminho de arquivo nem nome de projeto para o relatório;
- grava um HTML onde você mandar. Apagar o arquivo apaga o relatório. Não o coloque no git: ele mostra seu volume de uso e nomes de ferramentas.

Uso pessoal e não econômico fica fora da LGPD (art. 4º, I). Em trabalho ou para clientes, quem roda o script é o controlador e precisa de base legal (art. 7º; se os registros tiverem dados pessoais sensíveis, art. 11, que não admite legítimo interesse).

O Claude Code, e não esta skill, decide por quanto tempo os registros ficam: veja `cleanupPeriodDays` e, no app de desktop, `desktopSessionCleanupPeriodDays`.

## English

Not legal advice. Claude Code transcripts (`~/.claude/projects`) hold conversations, code and command output in plain text and may contain personal data. `panel.py` runs only on your computer and sends nothing to anyone. It uses dates, message ids, model names, usage numbers and tool names; it never copies conversation text, tool input, file paths or project names into the report. It writes one HTML file where you tell it; deleting the file deletes the report. Keep it out of git. Personal, non-economic use is outside Brazil's LGPD (art. 4, I); for work or client use, whoever runs the script is the controller and needs a legal basis (art. 7, or art. 11 for sensitive data). Retention of the transcripts is set by Claude Code (`cleanupPeriodDays`, `desktopSessionCleanupPeriodDays`), not by this skill.
