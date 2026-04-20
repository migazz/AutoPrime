/* ============================================================
   GALERIA.JS — Lógica da Galeria e Lightbox (Página de Detalhes)
============================================================ */

document.addEventListener('DOMContentLoaded', () => {
    // Referências Ficha Técnica (Tabs)
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => { b.classList.remove('active'); b.setAttribute('aria-selected', 'false'); });
            tabContents.forEach(c => { c.classList.remove('active'); c.hidden = true; });

            btn.classList.add('active');
            btn.setAttribute('aria-selected', 'true');
            const target = document.getElementById(btn.getAttribute('aria-controls'));
            if (target) {
                target.classList.add('active');
                target.hidden = false;
            }
        });
    });

    // Referências Galeria
    const fotoAtual = document.getElementById('fotoAtual');
    const thumbBtns = document.querySelectorAll('.thumb-btn');
    const btnPrev = document.getElementById('galeriaPrev');
    const btnNext = document.getElementById('galeriaNext');
    const btnFullscreen = document.getElementById('fullscreenBtn');

    // Referências Lightbox
    const lightbox = document.getElementById('lightbox');
    const lightboxImg = document.getElementById('lightboxImg');
    const lightboxClose = document.getElementById('lightboxClose');
    const lightboxPrev = document.getElementById('lightboxPrev');
    const lightboxNext = document.getElementById('lightboxNext');
    const lightboxOverlay = document.getElementById('lightboxOverlay');
    const lightboxCounter = document.querySelector('.lightbox-counter');

    // Referências Modal Interesse
    const modalInteresse = document.getElementById('modalInteresse');
    const btnInteresse = document.getElementById('btnInteresse');
    const btnInteresseClose = document.getElementById('modalClose');
    const modalOverlay = document.getElementById('modalOverlay');
    const formInteresse = document.getElementById('modalInteresseForm');

    // Dados Globais (Injetados via script no HTML)
    const fotos = window.FOTOS_DATA || [];
    let currentIndex = 0;

    /* ---------- Lógica Galeria Principal ---------- */
    const updateGaleria = (index) => {
        if (!fotos.length) return;
        currentIndex = index;

        // Fading effect
        fotoAtual.style.opacity = '0.5';
        setTimeout(() => {
            fotoAtual.src = fotos[currentIndex].src;
            fotoAtual.alt = fotos[currentIndex].alt;
            fotoAtual.style.opacity = '1';
        }, 150);

        thumbBtns.forEach((btn, idx) => {
            if (idx === currentIndex) {
                btn.classList.add('active');
                btn.setAttribute('aria-selected', 'true');
            } else {
                btn.classList.remove('active');
                btn.setAttribute('aria-selected', 'false');
            }
        });
    };

    const nextFoto = () => {
        if (currentIndex < fotos.length - 1) updateGaleria(currentIndex + 1);
        else updateGaleria(0);
    };

    const prevFoto = () => {
        if (currentIndex > 0) updateGaleria(currentIndex - 1);
        else updateGaleria(fotos.length - 1);
    };

    if (btnNext) btnNext.addEventListener('click', nextFoto);
    if (btnPrev) btnPrev.addEventListener('click', prevFoto);

    thumbBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const index = parseInt(btn.dataset.index);
            updateGaleria(index);
        });
    });

    /* ---------- Lógica Lightbox ---------- */
    const openLightbox = () => {
        if (!fotos.length) return;
        lightbox.hidden = false;
        document.body.style.overflow = 'hidden'; // block scroll
        updateLightboxImg();
    };

    const closeLightbox = () => {
        lightbox.hidden = true;
        document.body.style.overflow = '';
    };

    const updateLightboxImg = () => {
        lightboxImg.src = fotos[currentIndex].src;
        lightboxImg.alt = fotos[currentIndex].alt;
        if(lightboxCounter) lightboxCounter.textContent = `${currentIndex + 1} / ${fotos.length}`;
    };

    const nextLightbox = () => { nextFoto(); updateLightboxImg(); };
    const prevLightbox = () => { prevFoto(); updateLightboxImg(); };

    if (btnFullscreen) btnFullscreen.addEventListener('click', openLightbox);
    if (fotoAtual && fotos.length > 0) {
        fotoAtual.style.cursor = 'zoom-in';
        fotoAtual.addEventListener('click', openLightbox);
    }

    if (lightboxClose) lightboxClose.addEventListener('click', closeLightbox);
    if (lightboxOverlay) lightboxOverlay.addEventListener('click', closeLightbox);
    if (lightboxNext) lightboxNext.addEventListener('click', nextLightbox);
    if (lightboxPrev) lightboxPrev.addEventListener('click', prevLightbox);

    // Navegação por teclado (Lightbox)
    document.addEventListener('keydown', (e) => {
        if (!lightbox || lightbox.hidden) return;
        if (e.key === 'Escape') closeLightbox();
        if (e.key === 'ArrowRight') nextLightbox();
        if (e.key === 'ArrowLeft') prevLightbox();
    });

    /* ---------- Copiar Link ---------- */
    const btnCopy = document.getElementById('shareCopy');
    if (btnCopy) {
        btnCopy.addEventListener('click', async () => {
            try {
                await navigator.clipboard.writeText(window.location.href);
                const icon = btnCopy.querySelector('i');
                icon.className = 'fas fa-check';
                setTimeout(() => { icon.className = 'fas fa-link'; }, 2000);
            } catch (err) {
                console.error('Erro ao copiar link', err);
            }
        });
    }

    /* ---------- Modal Interesse ---------- */
    const openModalInteresse = () => {
        modalInteresse.hidden = false;
        document.body.style.overflow = 'hidden';
    };
    const closeModalInteresse = () => {
        modalInteresse.hidden = true;
        document.body.style.overflow = '';
    };

    if (btnInteresse) btnInteresse.addEventListener('click', openModalInteresse);
    if (btnInteresseClose) btnInteresseClose.addEventListener('click', closeModalInteresse);
    if (modalOverlay) modalOverlay.addEventListener('click', closeModalInteresse);

    // Envio Formulário Interesse (AJAX)
    if (formInteresse) {
        formInteresse.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = formInteresse.querySelector('button[type="submit"]');
            const feedback = document.getElementById('modalFeedback');

            if (!formInteresse.checkValidity()) {
                formInteresse.reportValidity();
                return;
            }

            const formData = new FormData(formInteresse);
            const dataOrig = Object.fromEntries(formData.entries());

            btn.disabled = true;
            btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Enviando...';
            feedback.style.display = 'none';

            try {
                const csrfMeta = document.querySelector('meta[name="csrf-token"]');
                const headers = { 'Content-Type': 'application/json' };
                if (csrfMeta) headers['X-CSRFToken'] = csrfMeta.content;

                const res = await fetch('/contato/enviar', {
                    method: 'POST',
                    headers: headers,
                    body: JSON.stringify(dataOrig)
                });
                const data = await res.json();

                if (data.sucesso) {
                    feedback.textContent = data.mensagem || 'Interesse registrado! Entraremos em contato em breve.';
                    feedback.className = 'form-feedback success';
                    formInteresse.reset();
                    setTimeout(closeModalInteresse, 3000);
                } else {
                    feedback.textContent = data.mensagem || 'Falha ao registrar interesse.';
                    feedback.className = 'form-feedback error';
                }
            } catch (err) {
                feedback.textContent = 'Erro ao comunicar com o servidor.';
                feedback.className = 'form-feedback error';
            } finally {
                feedback.style.display = 'block';
                btn.disabled = false;
                btn.innerHTML = '<i class="fas fa-paper-plane"></i> Enviar Interesse';
            }
        });
    }

});
