/* ============================================================
   MAIN.JS — Lógica Global do Site
============================================================ */

document.addEventListener('DOMContentLoaded', () => {

    /* ---------- Navbar Scroll Effect ---------- */
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        const checkScroll = () => {
            if (window.scrollY > 20) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        };
        window.addEventListener('scroll', checkScroll);
        checkScroll();
    }

    /* ---------- Botão Voltar ao Topo ---------- */
    const backToTop = document.getElementById('backToTop');
    if (backToTop) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 500) {
                backToTop.classList.add('visible');
            } else {
                backToTop.classList.remove('visible');
            }
        });
        backToTop.addEventListener('click', () => {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    /* ---------- Scroll Animado (Fade In) ---------- */
    const animatedEls = document.querySelectorAll('.animate-on-scroll');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

    animatedEls.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });

    /* ---------- Helper: enviar contato via AJAX ---------- */
    const getCSRFToken = () => {
        const meta = document.querySelector('meta[name="csrf-token"]');
        return meta ? meta.content : '';
    };

    const enviarContato = async (formData) => {
        const headers = {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        };
        const res = await fetch('/contato/enviar', {
            method: 'POST',
            headers: headers,
            body: JSON.stringify(formData)
        });
        return await res.json();
    };

    /* ---------- Contato Page Form (AJAX) ---------- */
    const contatoForm = document.getElementById('contatoPageForm');
    if (contatoForm) {
        contatoForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = document.getElementById('contatoPageBtn');
            const feedback = document.getElementById('contatoPageFeedback');

            // Validação simples
            if (!contatoForm.checkValidity()) {
                contatoForm.reportValidity();
                return;
            }

            const formData = new FormData(contatoForm);
            const dataOrig = Object.fromEntries(formData.entries());

            // Honeypot check
            if (dataOrig.website) return;

            btn.disabled = true;
            btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Enviando...';
            feedback.className = 'form-feedback';
            feedback.style.display = 'none';

            try {
                const data = await enviarContato(dataOrig);

                if (data.sucesso) {
                    feedback.textContent = data.mensagem || 'Mensagem enviada com sucesso! Entraremos em contato em breve.';
                    feedback.className = 'form-feedback success';
                    contatoForm.reset();
                } else {
                    feedback.textContent = data.mensagem || 'Erro ao enviar mensagem.';
                    feedback.className = 'form-feedback error';
                }
            } catch (err) {
                feedback.textContent = 'Erro de conexão. Tente novamente.';
                feedback.className = 'form-feedback error';
            } finally {
                feedback.style.display = 'block';
                btn.disabled = false;
                btn.innerHTML = '<i class="fas fa-paper-plane"></i> Enviar Mensagem';
            }
        });
    }

    /* ---------- Contato Rápido (Home) Form (AJAX) ---------- */
    const contatoRapidoForm = document.getElementById('contatoRapidoForm');
    if (contatoRapidoForm) {
        contatoRapidoForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = document.getElementById('contatoRapidoBtn');
            const feedback = document.getElementById('contatoRapidoFeedback');

            // Validação
            if (!contatoRapidoForm.checkValidity()) {
                contatoRapidoForm.reportValidity();
                return;
            }

            const formData = new FormData(contatoRapidoForm);
            const dataOrig = Object.fromEntries(formData.entries());

            // Honeypot check
            if (dataOrig.website) return;

            btn.disabled = true;
            btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Enviando...';
            feedback.className = 'form-feedback';
            feedback.style.display = 'none';

            try {
                const data = await enviarContato(dataOrig);

                if (data.sucesso) {
                    feedback.textContent = data.mensagem || 'Mensagem enviada! Entraremos em contato.';
                    feedback.className = 'form-feedback success';
                    contatoRapidoForm.reset();
                } else {
                    feedback.textContent = data.mensagem || 'Erro ao enviar mensagem.';
                    feedback.className = 'form-feedback error';
                }
            } catch (err) {
                feedback.textContent = 'Erro de conexão. Tente novamente.';
                feedback.className = 'form-feedback error';
            } finally {
                feedback.style.display = 'block';
                btn.disabled = false;
                btn.innerHTML = '<i class="fas fa-paper-plane"></i> Enviar Mensagem';
            }
        });
    }

});
