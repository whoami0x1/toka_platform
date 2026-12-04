document.querySelectorAll('.edit-icon').forEach(icon => {
    icon.addEventListener('click', () => {
        const section = icon.parentElement;
        const input = section.querySelector('input');
        const editing = section.classList.toggle('editing');
        input.readOnly = !editing;
        if (editing) input.focus();
    });
});