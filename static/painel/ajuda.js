// Ícone "i" com a explicação de cada coluna, campo e página. Os textos vêm de apps/panel/help.py.
(() => {
    const source = document.getElementById("panel-help");
    if (!source) return;
    const help = JSON.parse(source.textContent);

    function addIcon(target, text) {
        if (!target || !text) return;
        const button = document.createElement("button");
        button.type = "button";
        button.className = "help-icon";
        button.dataset.bsToggle = "tooltip";
        button.dataset.bsTitle = text;
        button.setAttribute("aria-label", `Ajuda: ${text}`);
        const icon = document.createElement("i");
        icon.className = "fas fa-circle-info";
        icon.setAttribute("aria-hidden", "true");
        button.append(icon);
        target.append(button);
    }

    addIcon(document.querySelector(".app-content-header h1"), help.page);

    for (const [name, text] of Object.entries(help.columns ?? {})) {
        addIcon(document.querySelector(`#result_list th.column-${CSS.escape(name)} .text`), text);
    }

    for (const [name, text] of Object.entries(help.fields ?? {})) {
        const label = document.querySelector(`label[for="id_${CSS.escape(name)}"].col-form-label`);
        addIcon(label, text);
        // O mesmo texto embaixo do campo ficaria repetido. Textos diferentes, como as regras da senha, ficam
        const below = label?.parentElement.querySelector(".help-block");
        if (below && below.textContent.trim() === text.trim()) below.hidden = true;
    }

    for (const [prefix, columns] of Object.entries(help.inlines ?? {})) {
        const group = document.getElementById(`${prefix}-group`);
        for (const [name, text] of Object.entries(columns)) {
            const header = group?.querySelector(`th.column-${CSS.escape(name)}`);
            header?.querySelector("img.help")?.remove();
            addIcon(header, text);
        }
    }

    document.querySelectorAll('.help-icon[data-bs-toggle="tooltip"]').forEach((button) => {
        new bootstrap.Tooltip(button, { container: "body" });
    });
})();
