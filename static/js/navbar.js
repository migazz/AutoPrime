/* ============================================================
   NAVBAR.JS — Menu Mobile (Drawer) e Hamburger
============================================================ */

document.addEventListener('DOMContentLoaded', () => {

    const hamburgerBtn = document.getElementById('hamburgerBtn');
    const mobileMenu = document.getElementById('mobileMenu');
    const mobileClose = document.getElementById('mobileClose');
    const mobileOverlay = document.getElementById('mobileOverlay');

    if (!hamburgerBtn || !mobileMenu) return;

    const openMenu = () => {
        mobileMenu.classList.add('open');
        mobileMenu.setAttribute('aria-hidden', 'false');
        if (mobileOverlay) {
            mobileOverlay.classList.add('visible');
            mobileOverlay.setAttribute('aria-hidden', 'false');
        }
        hamburgerBtn.classList.add('active');
        hamburgerBtn.setAttribute('aria-expanded', 'true');
        document.body.style.overflow = 'hidden';

        // Focus trap — foco no primeiro link
        const firstLink = mobileMenu.querySelector('a, button');
        if (firstLink) firstLink.focus();
    };

    const closeMenu = () => {
        mobileMenu.classList.remove('open');
        mobileMenu.setAttribute('aria-hidden', 'true');
        if (mobileOverlay) {
            mobileOverlay.classList.remove('visible');
            mobileOverlay.setAttribute('aria-hidden', 'true');
        }
        hamburgerBtn.classList.remove('active');
        hamburgerBtn.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';

        // Devolver foco ao botão hamburger
        hamburgerBtn.focus();
    };

    hamburgerBtn.addEventListener('click', () => {
        const isOpen = hamburgerBtn.getAttribute('aria-expanded') === 'true';
        if (isOpen) closeMenu();
        else openMenu();
    });

    if (mobileClose) mobileClose.addEventListener('click', closeMenu);
    if (mobileOverlay) mobileOverlay.addEventListener('click', closeMenu);

    // Fechar com Escape
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && hamburgerBtn.getAttribute('aria-expanded') === 'true') {
            closeMenu();
        }
    });

    // Fechar ao clicar em link do menu mobile
    const mobileLinks = mobileMenu.querySelectorAll('.mobile-links a');
    mobileLinks.forEach(link => {
        link.addEventListener('click', closeMenu);
    });

    /* ---------- Slider Destaques (Home) ---------- */
    const sliderTrack = document.getElementById('sliderTrack');
    const sliderPrev = document.getElementById('sliderPrev');
    const sliderNext = document.getElementById('sliderNext');
    const sliderDots = document.querySelectorAll('.slider-dot');

    if (sliderTrack && sliderPrev && sliderNext) {
        let sliderIndex = 0;
        const cards = sliderTrack.querySelectorAll('.veiculo-card');
        const totalCards = cards.length;

        const getCardsPerView = () => {
            if (window.innerWidth >= 1024) return 3;
            if (window.innerWidth >= 640) return 2;
            return 1;
        };

        const updateSlider = () => {
            const perView = getCardsPerView();
            const maxIndex = Math.max(totalCards - perView, 0);
            if (sliderIndex > maxIndex) sliderIndex = maxIndex;
            if (sliderIndex < 0) sliderIndex = 0;

            const cardWidth = cards[0] ? cards[0].offsetWidth : 300;
            const gap = 24; // gap do CSS
            const translateX = sliderIndex * (cardWidth + gap);
            sliderTrack.style.transform = `translateX(-${translateX}px)`;

            // Atualizar dots
            sliderDots.forEach((dot, i) => {
                dot.classList.toggle('active', i === sliderIndex);
                dot.setAttribute('aria-selected', i === sliderIndex ? 'true' : 'false');
            });

            // Desabilitar botões nos limites
            sliderPrev.disabled = sliderIndex === 0;
            sliderNext.disabled = sliderIndex >= maxIndex;
        };

        sliderNext.addEventListener('click', () => {
            sliderIndex++;
            updateSlider();
        });

        sliderPrev.addEventListener('click', () => {
            sliderIndex--;
            updateSlider();
        });

        sliderDots.forEach(dot => {
            dot.addEventListener('click', () => {
                sliderIndex = parseInt(dot.dataset.index) || 0;
                updateSlider();
            });
        });

        // Atualizar no resize
        window.addEventListener('resize', updateSlider);

        // Init
        updateSlider();

        // Auto-play sutil (para cada 5s)
        let autoplay = setInterval(() => {
            const perView = getCardsPerView();
            const maxIndex = Math.max(totalCards - perView, 0);
            if (sliderIndex < maxIndex) sliderIndex++;
            else sliderIndex = 0;
            updateSlider();
        }, 5000);

        // Pausar autoplay ao hover
        const sliderWrapper = sliderTrack.closest('.slider-wrapper');
        if (sliderWrapper) {
            sliderWrapper.addEventListener('mouseenter', () => clearInterval(autoplay));
            sliderWrapper.addEventListener('mouseleave', () => {
                autoplay = setInterval(() => {
                    const perView = getCardsPerView();
                    const maxIndex = Math.max(totalCards - perView, 0);
                    if (sliderIndex < maxIndex) sliderIndex++;
                    else sliderIndex = 0;
                    updateSlider();
                }, 5000);
            });
        }
    }

    /* ---------- Contadores Animados (Home) ---------- */
    const statNumbers = document.querySelectorAll('.stat-number');
    if (statNumbers.length) {
        const animateCounter = (el) => {
            const parent = el.closest('.stat-card');
            const target = parseInt(parent?.dataset?.target) || 0;
            const suffix = parent?.dataset?.suffix || '';
            const duration = 2000;
            const step = Math.max(1, Math.floor(target / (duration / 16)));
            let current = 0;

            const update = () => {
                current += step;
                if (current >= target) {
                    el.textContent = target.toLocaleString('pt-BR') + suffix;
                    return;
                }
                el.textContent = current.toLocaleString('pt-BR') + suffix;
                requestAnimationFrame(update);
            };
            update();
        };

        const counterObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    animateCounter(entry.target);
                    counterObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });

        statNumbers.forEach(el => counterObserver.observe(el));
    }

    /* ---------- Ano atual no footer ---------- */
    const anoEl = document.getElementById('anoAtual');
    if (anoEl) anoEl.textContent = new Date().getFullYear();

});
