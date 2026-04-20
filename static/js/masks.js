/* ============================================================
   MASKS.JS — Máscaras de Input para Telefone, Moeda e KM
   AutoPrime Veículos Seminovos (Elite Edition)
============================================================ */

document.addEventListener('DOMContentLoaded', () => {
    // Máscara para Telefone (Celular e Fixo)
    const handlePhone = (event) => {
        let input = event.target;
        input.value = phoneMask(input.value);
    };

    const phoneMask = (value) => {
        if (!value) return "";
        value = value.replace(/\D/g, "");
        value = value.replace(/(\d{2})(\d)/, "($1) $2");
        value = value.replace(/(\d{5})(\d)/, "$1-$2");
        return value.substring(0, 15);
    };

    // Máscara para Moeda (Real)
    const handleCurrency = (event) => {
        let input = event.target;
        formatCurrencyInput(input);
    };

    const formatCurrencyInput = (input) => {
        let value = input.value.replace(/\D/g, "");

        if (!value || value === "0" || value === "00") {
            input.value = "";
            return;
        }

        // Remove zeros à esquerda excessivos
        value = value.replace(/^0+/, "") || "0";

        // Garante pelo menos 3 dígitos para ter centavos
        while (value.length < 3) {
            value = "0" + value;
        }

        // Separa parte inteira e centavos
        const inteiro = value.slice(0, -2);
        const centavos = value.slice(-2);

        // Adiciona pontos de milhar na parte inteira
        const inteiroFormatado = inteiro.replace(/\B(?=(\d{3})+(?!\d))/g, ".");

        input.value = `R$ ${inteiroFormatado},${centavos}`;
    };

    // Máscara para Quilometragem
    const handleKM = (event) => {
        let input = event.target;
        formatKMInput(input);
    };

    const formatKMInput = (input) => {
        let value = input.value.replace(/\D/g, "");

        if (!value) {
            input.value = "";
            return;
        }

        // Remove zeros à esquerda
        value = value.replace(/^0+/, "") || "0";

        // Adiciona pontos de milhar
        value = value.replace(/\B(?=(\d{3})+(?!\d))/g, ".");

        input.value = value + " km";
    };

    // Aplica máscaras nos seletores específicos
    const phoneInputs = document.querySelectorAll('input[type="tel"], .mask-phone');
    phoneInputs.forEach(input => {
        input.addEventListener('input', handlePhone);
        if (input.value) input.value = phoneMask(input.value);
    });

    const currencyInputs = document.querySelectorAll('.mask-currency');
    currencyInputs.forEach(input => {
        input.addEventListener('input', handleCurrency);
        // Inicialização: converter valor do backend (formato float como "89900.00") para formato visual
        if (input.value && !input.value.includes('R$')) {
            let valFloat = parseFloat(input.value);
            if (!isNaN(valFloat) && valFloat > 0) {
                // Converte para centavos em string e aplica a máscara
                let centavos = Math.round(valFloat * 100).toString();
                input.value = centavos;
                formatCurrencyInput(input);
            }
        }
    });

    const kmInputs = document.querySelectorAll('.mask-km');
    kmInputs.forEach(input => {
        input.addEventListener('input', handleKM);
        // Inicialização: converter valor numérico do backend para formato visual
        if (input.value && !input.value.includes('km')) {
            let valInt = parseInt(input.value);
            if (!isNaN(valInt) && valInt >= 0) {
                input.value = valInt.toString();
                formatKMInput(input);
            }
        }
    });

    // ========================================
    // INTERCEPTADOR DE FORMULÁRIO:
    // Remove as máscaras antes de submeter,
    // garantindo que o backend receba valores limpos
    // ========================================
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', () => {
            // Limpar campos de moeda: "R$ 89.900,00" -> "89900.00"
            form.querySelectorAll('.mask-currency').forEach(input => {
                let raw = input.value
                    .replace('R$ ', '')
                    .replace(/\./g, '')   // Remove pontos de milhar
                    .replace(',', '.');    // Troca vírgula decimal por ponto
                input.value = raw || '0';
            });

            // Limpar campos de KM: "45.000 km" -> "45000"
            form.querySelectorAll('.mask-km').forEach(input => {
                let raw = input.value
                    .replace(' km', '')
                    .replace(/\./g, '');   // Remove pontos de milhar
                input.value = raw || '0';
            });
        });
    });
});
