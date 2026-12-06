document.addEventListener('DOMContentLoaded', () => {
    fetchData();
    initAddForm();
});

function showApiMessage(text, type = 'success') {
    const messageBox = document.getElementById('message');
    if (!messageBox) return;

    const isError = type === 'error';
    messageBox.className = `px-5 py-3.5 rounded-2xl text-sm font-semibold text-center border shadow-xs ${
        isError
            ? 'bg-red-50 text-red-700 border-red-200'
            : 'bg-rose-100 text-rose-900 border-rose-200'
    }`;
    messageBox.textContent = text;
    messageBox.classList.remove('hidden');
}

function hideApiMessage() {
    const messageBox = document.getElementById('message');
    if (!messageBox) return;
    messageBox.textContent = '';
    messageBox.classList.add('hidden');
}

// Функція для завантаження та відображення даних
async function fetchData() {
    const dataList = document.getElementById('dataList');
    const loading = document.getElementById('loading');

    if (!dataList) return;

    if (loading) loading.classList.remove('hidden');
    hideApiMessage();

    try {
        const response = await fetch('/api/v1/products');

        if (!response.ok) {
            throw new Error(`Помилка сервера: ${response.status}`);
        }

        const rawData = await response.json();
        const items = Array.isArray(rawData)
            ? rawData
            : (rawData.items || rawData.products || rawData.data || []);

        dataList.innerHTML = '';

        if (items.length === 0) {
            dataList.innerHTML = `
                <div class="text-center bg-white border border-rose-100 rounded-2xl p-6 text-stone-600 text-sm">
                    Список поки що порожній.
                </div>
            `;
            return;
        }

        items.forEach((item) => {
            const card = document.createElement('div');
            card.className = 'bg-white border border-rose-100 rounded-2xl p-4 sm:p-5 shadow-2xs flex flex-col sm:flex-row sm:items-center justify-between gap-3 transition duration-200 hover:shadow-sm';

            const infoBox = document.createElement('div');
            infoBox.className = 'space-y-1';

            const title = document.createElement('h3');
            title.className = 'text-base sm:text-lg font-bold text-stone-900';
            title.textContent = item.title || item.name || 'Без назви';

            const desc = document.createElement('p');
            desc.className = 'text-sm text-stone-600 leading-relaxed';
            desc.textContent = item.description || 'Опис відсутній';

            infoBox.appendChild(title);
            infoBox.appendChild(desc);
            card.appendChild(infoBox);

            if (item.price !== undefined && item.price !== null && item.price !== '') {
                const priceBadge = document.createElement('div');
                priceBadge.className = 'text-base sm:text-lg font-bold text-rose-600 bg-rose-50 border border-rose-200/70 px-3.5 py-1.5 rounded-full self-start sm:self-center shrink-0';
                priceBadge.textContent = `${item.price} ₴`;
                card.appendChild(priceBadge);
            }

            dataList.appendChild(card);
        });
    } catch (error) {
        console.error('Помилка завантаження:', error);
        showApiMessage('Не вдалося завантажити дані. Перевірте з’єднання з сервером.', 'error');
        dataList.innerHTML = `
            <div class="text-center bg-red-50/70 border border-red-200 rounded-2xl p-6 text-red-700 text-sm">
                Не вдалося завантажити список записів.
            </div>
        `;
    } finally {
        if (loading) loading.classList.add('hidden');
    }
}

// Обробка відправки форми (POST-запит)
function initAddForm() {
    const addForm = document.getElementById('addForm');
    if (!addForm) return;

    addForm.addEventListener('submit', async (event) => {
        event.preventDefault();

        const titleInput = document.getElementById('titleInput');
        const priceInput = document.getElementById('priceInput');
        const descInput = document.getElementById('descriptionInput');
        const submitBtn = document.getElementById('addSubmitBtn') || addForm.querySelector('button[type="submit"]');

        const title = titleInput ? titleInput.value.trim() : '';
        const priceRaw = priceInput ? priceInput.value.trim() : '';
        const price = Number(priceRaw);
        const description = descInput ? descInput.value.trim() : '';

        if (!title) {
            showApiMessage("Будь ласка, заповніть обов'язкове поле (назву)!", 'error');
            return;
        }

        if (priceRaw === '' || Number.isNaN(price) || price < 0) {
            showApiMessage('Будь ласка, введіть коректну ціну (0 або більше).', 'error');
            return;
        }

        const requestData = {
            title,
            price,
            description
        };

        const originalBtnText = submitBtn ? submitBtn.textContent : 'Додати';
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.textContent = 'Додавання...';
        }

        try {
            const response = await fetch('/api/v1/products', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestData)
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.message || errorData.error || `Помилка сервера: ${response.status}`);
            }

            showApiMessage('Запис успішно додано!', 'success');
            addForm.reset();
            await fetchData();
        } catch (error) {
            console.error('Помилка при додаванні:', error);
            showApiMessage(`Не вдалося додати запис: ${error.message}`, 'error');
        } finally {
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.textContent = originalBtnText;
            }
        }
    });
}