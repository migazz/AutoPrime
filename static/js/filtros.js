/* ============================================================
   FILTROS.JS — Lógica da página de Estoque (Filtros Avançados)
============================================================ */

document.addEventListener('DOMContentLoaded', () => {

    /* ---------- Filtros Mobile ---------- */
    const btnToggle = document.getElementById('filtrosToggle');
    const sidebar = document.getElementById('filtrosSidebar');
    const btnClose = document.getElementById('filtrosClose');
    const overlay = document.getElementById('filtrosOverlay');

    const openFiltros = () => {
        sidebar.classList.add('open');
        overlay.classList.add('active');
        document.body.style.overflow = 'hidden';
    };
    const closeFiltros = () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('active');
        document.body.style.overflow = '';
    };

    if(btnToggle) btnToggle.addEventListener('click', openFiltros);
    if(btnClose) btnClose.addEventListener('click', closeFiltros);
    if(overlay) overlay.addEventListener('click', closeFiltros);

    /* ---------- Dual Range Slider Genérico ---------- */
    function initDualRange(idPrefix, formatMoney = false) {
        const inputMin = document.getElementById(`${idPrefix}Min`);
        const inputMax = document.getElementById(`${idPrefix}Max`);
        const trackFill = document.getElementById(`${idPrefix}Fill`);
        const valMinTxt = document.getElementById(`${idPrefix}MinVal`);
        const valMaxTxt = document.getElementById(`${idPrefix}MaxVal`);
        const wrapper = inputMin?.closest('.dual-range-wrapper');

        if (!inputMin || !inputMax || !wrapper) return;

        const maxRange = parseFloat(wrapper.dataset.max);
        const minRange = parseFloat(wrapper.dataset.min);

        const format = (v) => formatMoney ? parseFloat(v).toLocaleString('pt-BR') : v;

        const updateSliders = () => {
            let minVal = parseFloat(inputMin.value);
            let maxVal = parseFloat(inputMax.value);

            if (minVal > maxVal) {
                let tmp = minVal;
                minVal = maxVal;
                maxVal = tmp;
            }

            const percentMin = ((minVal - minRange) / (maxRange - minRange)) * 100;
            const percentMax = ((maxVal - minRange) / (maxRange - minRange)) * 100;

            trackFill.style.left = `${percentMin}%`;
            trackFill.style.width = `${percentMax - percentMin}%`;

            valMinTxt.textContent = format(minVal);
            valMaxTxt.textContent = maxVal >= maxRange ? format(maxVal) + '+' : format(maxVal);
        };

        inputMin.addEventListener('input', updateSliders);
        inputMax.addEventListener('input', updateSliders);
        updateSliders();
    }

    initDualRange('price', true);
    initDualRange('year', false);

    /* ---------- Seleção de Cor ---------- */
    const coresGrid = document.getElementById('coresGrid');
    const corInput = document.getElementById('corInput');

    if (coresGrid && corInput) {
        coresGrid.addEventListener('click', (e) => {
            const btn = e.target.closest('.cor-chip');
            if (btn) {
                // Remove active class from all
                coresGrid.querySelectorAll('.cor-chip').forEach(c => c.classList.remove('active'));
                btn.classList.add('active');
                corInput.value = btn.dataset.cor;
            }
        });
    }

    /* ---------- Marca -> Modelo dependente via Fetch ---------- */
    const filtroMarca = document.getElementById('filtroMarca');
    const filtroModelo = document.getElementById('filtroModelo');

    if (filtroMarca && filtroModelo) {
        filtroMarca.addEventListener('change', async () => {
            const marca = filtroMarca.value;
            filtroModelo.innerHTML = '<option value="">Todos os modelos</option>';
            if (!marca) return;

            try {
                const res = await fetch(`/api/modelos?marca=${encodeURIComponent(marca)}`);
                const data = await res.json();

                if (Array.isArray(data)) {
                    data.forEach(modelo => {
                        const opt = document.createElement('option');
                        opt.value = modelo;
                        opt.textContent = modelo;
                        filtroModelo.appendChild(opt);
                    });
                }
            } catch (err) {
                console.error('Erro ao buscar modelos', err);
            }
        });
    }

    /* ---------- Ordenação Submit ---------- */
    const ordemSelect = document.getElementById('ordemSelect');
    if (ordemSelect) {
        ordemSelect.addEventListener('change', () => {
            // Cria um input hidden no form pra passar a ordenação e submete
            const form = document.getElementById('filtrosForm');
            let inputOrd = document.createElement('input');
            inputOrd.type = 'hidden';
            inputOrd.name = 'ordem';
            inputOrd.value = ordemSelect.value;
            form.appendChild(inputOrd);
            form.submit();
        });
    }

});
