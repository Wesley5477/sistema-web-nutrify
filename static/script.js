document.addEventListener('DOMContentLoaded', () => {
    const toastContainer = document.getElementById('toast-container');

    function showToast(text, type = 'success') {
        if (!toastContainer) return;
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `<strong>${type === 'success' ? 'Sucesso' : 'Erro'}</strong><span>${text}</span>`;
        toastContainer.appendChild(toast);
        setTimeout(() => toast.remove(), 3000);
    }

    async function addToCart(url) {
        try {
            const response = await fetch(url, {
                method: 'GET',
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });

            if (response.ok) {
                const data = await response.json();
                showToast(data.message || 'Produto adicionado ao carrinho!');
            } else {
                showToast('Erro ao adicionar.', 'error');
            }
        } catch (error) {
            window.location.href = url;
        }
    }

    document.querySelectorAll('.remove-from-cart-form').forEach(form => {
        form.addEventListener('submit', (event) => {
            event.preventDefault();
            event.stopImmediatePropagation();
            
            fetch(form.action, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            })
            .then(r => r.json())
            .then(data => {
                showToast(data.message || 'Produto removido!');
                setTimeout(() => window.location.reload(), 700);
            })
            .catch(() => form.submit());
        });
    });
});