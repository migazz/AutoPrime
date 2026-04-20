/* ============================================================
   ADMIN.JS — Lógica do Painel Administrativo
============================================================ */

document.addEventListener('DOMContentLoaded', () => {

    /* ---------- Sidebar Toggle ---------- */
    const sidebar = document.getElementById('adminSidebar');
    const toggleBtn = document.getElementById('sidebarToggle');
    const closeBtn = document.getElementById('sidebarClose');
    const overlay = document.getElementById('adminOverlay');

    const openSidebar = () => {
        sidebar.classList.add('open');
        overlay.classList.add('visible');
        if(toggleBtn) toggleBtn.setAttribute('aria-expanded', 'true');
        document.body.style.overflow = 'hidden';
    };

    const closeSidebar = () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('visible');
        if(toggleBtn) toggleBtn.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
    };

    if(toggleBtn) toggleBtn.addEventListener('click', openSidebar);
    if(closeBtn) closeBtn.addEventListener('click', closeSidebar);
    if(overlay) overlay.addEventListener('click', closeSidebar);

    /* ---------- Flash Messages Auto Remove ---------- */
    const flashes = document.querySelectorAll('.flash');
    if (flashes.length > 0) {
        setTimeout(() => {
            flashes.forEach(f => {
                f.style.opacity = '0';
                f.style.transform = 'translateX(100%)';
                setTimeout(() => f.remove(), 300);
            });
        }, 5000);
    }

    /* ---------- Toggle Async Buttons (Ativo/Destaque veículos) ---------- */
    document.querySelectorAll('button[data-action="toggle-ativo"], button[data-action="toggle-destaque"]').forEach(btn => {
        btn.addEventListener('click', async () => {
            const id = btn.dataset.id;
            const action = btn.dataset.action === 'toggle-ativo' ? 'ativo' : 'destaque';

            try {
                const res = await fetch(`/admin/api/veiculo/${id}/toggle-${action}`, {
                    method: 'POST',
                    headers: { 'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content }
                });
                const data = await res.json();

                if (data.ok) {
                    const novoEstado = data.novo_estado;
                    if (action === 'ativo') {
                        btn.className = `toggle-btn ${novoEstado ? 'toggle-btn--on' : ''}`;
                        btn.innerHTML = `<i class="fas ${novoEstado ? 'fa-check-circle' : 'fa-times-circle'}"></i> ${novoEstado ? 'Ativo' : 'Inativo'}`;
                    } else {
                        btn.className = `toggle-btn ${novoEstado ? 'toggle-btn--gold' : ''}`;
                        btn.innerHTML = `<i class="fas fa-star"></i> ${novoEstado ? 'Sim' : 'Não'}`;
                    }
                    btn.setAttribute('aria-pressed', novoEstado ? 'true' : 'false');
                } else {
                    alert('Erro ao atualizar: ' + data.erro);
                }
            } catch (e) {
                alert('Erro de conexão ao tentar atualizar status.');
            }
        });
    });

    /* ---------- Marcar Contato como Lido Dashboard ---------- */
    document.querySelectorAll('.marcar-lido-btn').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.stopPropagation();
            const id = btn.dataset.id;
            try {
                const res = await fetch(`/admin/api/contato/${id}/marcar-lido`, {
                    method: 'POST',
                    headers: { 'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content }
                });
                const data = await res.json();
                if (data.ok) {
                    const item = btn.closest('.mini-list-item');
                    item.classList.remove('mini-list-item--unread');
                    btn.remove(); // remove o botão pois ja está lido
                }
            } catch (err) {
                console.error(err);
            }
        });
    });

});
