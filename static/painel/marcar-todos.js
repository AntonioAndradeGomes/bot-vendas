// "Marcar todos" na página de apagar categoria
const toggle = document.getElementById("toggle-products");
const boxes = [...document.querySelectorAll('input[name="delete_products"]')];

function syncToggle() {
    const checked = boxes.filter((box) => box.checked).length;
    toggle.checked = checked === boxes.length;
    toggle.indeterminate = checked > 0 && checked < boxes.length;
}

if (toggle) {
    toggle.addEventListener("change", () => {
        boxes.forEach((box) => { box.checked = toggle.checked; });
    });
    boxes.forEach((box) => box.addEventListener("change", syncToggle));
    // O navegador pode manter marcas antigas ao voltar para a página
    syncToggle();
}
