/**
 * Gestão Diocesana - Main JavaScript
 * Handles form submission, AJAX requests, and UI interactions
 */

// Utility: Display toast notifications
function showToast(message, type = 'success') {
    const toastContainer = document.getElementById('toastContainer');
    const toastId = 'toast-' + Date.now();

    const bgClass = type === 'success' ? 'bg-success' :
        type === 'error' ? 'bg-danger' :
            type === 'warning' ? 'bg-warning' : 'bg-info';

    const toastHTML = `
        <div id="${toastId}" class="toast align-items-center text-white ${bgClass} border-0" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    <i class="bi bi-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;

    toastContainer.insertAdjacentHTML('beforeend', toastHTML);

    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, { delay: 4000 });
    toast.show();

    // Remove toast from DOM after hiding
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

// Currency formatting
function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(value);
}

// Convert currency string to centavos
function convertToCentavos(valorString) {
    // Remove R$, espaços e separadores
    const cleaned = valorString.replace(/[R$\s.]/g, '').replace(',', '.');
    const float = parseFloat(cleaned);
    return Math.round(float * 100);
}

// Currency input mask
function applyCurrencyMask(input) {
    input.addEventListener('input', function (e) {
        let value = e.target.value.replace(/\D/g, '');

        if (value.length === 0) {
            e.target.value = '0,00';
            return;
        }

        // Convert to cents format
        value = value.padStart(3, '0');
        const intPart = value.slice(0, -2);
        const decPart = value.slice(-2);

        // Add thousands separator
        const formatted = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ',' + decPart;
        e.target.value = formatted;
    });

    // Set initial value
    if (!input.value) {
        input.value = '0,00';
    }
}

// Initialize form handlers
document.addEventListener('DOMContentLoaded', function () {

    // Apply currency mask to valor input
    const valorInput = document.getElementById('valor');
    if (valorInput) {
        applyCurrencyMask(valorInput);
    }

    // Handle tipo change - show/hide categoria
    const tipoSelect = document.getElementById('tipo');
    const categoriaContainer = document.getElementById('categoriaContainer');
    const categoriaSelect = document.getElementById('categoria');

    if (tipoSelect && categoriaContainer) {
        tipoSelect.addEventListener('change', function () {
            if (this.value === 'SAIDA') {
                categoriaContainer.style.display = 'block';
                categoriaSelect.required = true;
            } else {
                categoriaContainer.style.display = 'none';
                categoriaSelect.required = false;
                categoriaSelect.value = '';
            }
        });
    }

    // Set default dates
    const dataLancamentoInput = document.getElementById('dataLancamento');
    const mesCompetenciaInput = document.getElementById('mesCompetencia');

    if (dataLancamentoInput && !dataLancamentoInput.value) {
        const today = new Date().toISOString().split('T')[0];
        dataLancamentoInput.value = today;
    }

    if (mesCompetenciaInput && !mesCompetenciaInput.value) {
        // Use current mes from global variable or calculate
        if (typeof window.currentMes !== 'undefined') {
            mesCompetenciaInput.value = window.currentMes;
        } else {
            const now = new Date();
            const currentMonth = now.toISOString().slice(0, 7);
            mesCompetenciaInput.value = currentMonth;
        }
    }

    // Handle form submission
    const btnSalvar = document.getElementById('btnSalvarLancamento');
    const form = document.getElementById('formNovoLancamento');

    if (btnSalvar && form) {
        btnSalvar.addEventListener('click', function (e) {
            e.preventDefault();

            // Validate form
            if (!form.checkValidity()) {
                form.reportValidity();
                return;
            }

            // Get form data
            const descricao = document.getElementById('descricao').value;
            const tipo = document.getElementById('tipo').value;
            const valorString = document.getElementById('valor').value;
            const dataLancamento = document.getElementById('dataLancamento').value;
            const mesCompetencia = document.getElementById('mesCompetencia').value;
            const categoria = tipo === 'SAIDA' ? document.getElementById('categoria').value : null;

            // Validate valor
            const valorCentavos = convertToCentavos(valorString);
            if (valorCentavos <= 0) {
                showToast('O valor deve ser maior que zero', 'error');
                return;
            }

            // Validate categoria for SAIDA
            if (tipo === 'SAIDA' && !categoria) {
                showToast('Categoria é obrigatória para saídas', 'error');
                return;
            }

            // Prepare data
            const transactionData = {
                descricao: descricao,
                tipo: tipo,
                valor_centavos: valorCentavos,
                data_lancamento: dataLancamento,
                mes_competencia: mesCompetencia,
                categoria: categoria
            };

            // Disable button
            btnSalvar.disabled = true;
            btnSalvar.innerHTML = '<i class="bi bi-hourglass-split"></i> Salvando...';

            // Send AJAX request
            fetch('/transactions', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(transactionData)
            })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showToast(data.error, 'error');
                        btnSalvar.disabled = false;
                        btnSalvar.innerHTML = '<i class="bi bi-save"></i> Salvar Lançamento';
                    } else {
                        showToast('Lançamento criado com sucesso!', 'success');

                        // Close modal
                        const modal = bootstrap.Modal.getInstance(document.getElementById('modalNovoLancamento'));
                        modal.hide();

                        // Reset form
                        form.reset();
                        categoriaContainer.style.display = 'none';

                        // Reload page after short delay
                        setTimeout(() => {
                            window.location.reload();
                        }, 1000);
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showToast('Erro ao salvar lançamento', 'error');
                    btnSalvar.disabled = false;
                    btnSalvar.innerHTML = '<i class="bi bi-save"></i> Salvar Lançamento';
                });
        });
    }

    // Reset form when modal is closed
    const modal = document.getElementById('modalNovoLancamento');
    if (modal) {
        modal.addEventListener('hidden.bs.modal', function () {
            form.reset();
            if (categoriaContainer) {
                categoriaContainer.style.display = 'none';
            }
            if (btnSalvar) {
                btnSalvar.disabled = false;
                btnSalvar.innerHTML = '<i class="bi bi-save"></i> Salvar Lançamento';
            }
        });
    }
});

// Delete transaction using custom modal
let pendingTransactionId = null;

function deleteTransaction(transactionId) {
    // Store transaction ID for confirmation
    pendingTransactionId = transactionId;

    // Show Bootstrap modal
    const modal = new bootstrap.Modal(document.getElementById('modalDeleteTransaction'));
    modal.show();
}

// Handle delete transaction confirmation
document.addEventListener('DOMContentLoaded', function () {
    const btnConfirmDeleteTransaction = document.getElementById('btnConfirmDeleteTransaction');

    if (btnConfirmDeleteTransaction) {
        btnConfirmDeleteTransaction.addEventListener('click', function () {
            if (!pendingTransactionId) return;

            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('modalDeleteTransaction'));
            modal.hide();

            // Execute deletion
            fetch(`/transactions/${pendingTransactionId}`, {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showToast(data.error, 'error');
                    } else {
                        showToast('Lançamento excluído com sucesso!', 'success');
                        setTimeout(() => {
                            window.location.reload();
                        }, 1000);
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showToast('Erro ao excluir lançamento', 'error');
                });

            // Reset pending ID
            pendingTransactionId = null;
        });
    }
});

// Delete entire month history using custom modal
let pendingMonthToDelete = null;

function deleteMonthHistory(mes) {
    // Store month for confirmation
    pendingMonthToDelete = mes;

    // Show Bootstrap modal
    const modal = new bootstrap.Modal(document.getElementById('modalDeleteMonth'));
    modal.show();
}

// Handle delete month confirmation (must be outside DOMContentLoaded)
document.addEventListener('DOMContentLoaded', function () {
    const btnConfirmDeleteMonth = document.getElementById('btnConfirmDeleteMonth');

    if (btnConfirmDeleteMonth) {
        btnConfirmDeleteMonth.addEventListener('click', function () {
            if (!pendingMonthToDelete) return;

            const mes = pendingMonthToDelete;

            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('modalDeleteMonth'));
            modal.hide();

            // Execute deletion
            fetch(`/mes/${mes}/delete`, {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json',
                }
            })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showToast(data.error, 'error');
                    } else {
                        showToast(`${data.message} (${data.count} registros excluídos)`, 'success');
                        setTimeout(() => {
                            // Redireciona para o mês atual
                            const now = new Date();
                            const currentMonth = now.toISOString().slice(0, 7);
                            window.location.href = `/mes/${currentMonth}`;
                        }, 2000);
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showToast('Erro ao excluir histórico do mês', 'error');
                });

            // Reset pending month
            pendingMonthToDelete = null;
        });
    }
});
