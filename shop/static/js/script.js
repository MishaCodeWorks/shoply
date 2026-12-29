// Бокове меню
const element = document.getElementById("categories-list");

if (element) {
    element.style.display = "none";
}

function toggleSidebar() {
    if (!element) return;

    if (element.style.display === "none") {
        element.style.display = "block";
    } else {
        element.style.display = "none";
    }
}

// Модальне вікно виходу
const openLogoutButton = document.getElementById('open-logout-modal');
const cancelLogoutButton = document.querySelector('.logout-modal-no');
const logoutModal = document.getElementById('logout-modal');

// Відкриття вікна
if (openLogoutButton && logoutModal) {
    openLogoutButton.addEventListener('click', () => {
        logoutModal.hidden = false;
    });
}

// Закриття вікна
if (cancelLogoutButton && logoutModal) {
    cancelLogoutButton.addEventListener('click', () => {
        logoutModal.hidden = true;
    });
}

//Кнопка очистити кошик
const openClearButton = document.getElementById('open-cart-clear')
const cancelClearButton = document.getElementById('cart-clear-no')
const clearModal = document.getElementById('clear-modal')

if (openClearButton && clearModal) {
    openClearButton.addEventListener('click', () => {
        clearModal.hidden = false;
    });
}

if (cancelClearButton && clearModal) {
    cancelClearButton.addEventListener('click', () => {
        clearModal.hidden = true;
    });
}

// Закриття модального вікна клавішею Escape
if (clearModal) {
    document.addEventListener('keydown', (event) => {
        if (event.key === "Escape" && !clearModal.hidden) {
            clearModal.hidden = true;
        }
    });
}

// Бокове меню налаштування кнопок
const parentButtons = document.querySelectorAll('.parent-btn');
parentButtons.forEach((button) => {
    button.addEventListener('click', () => {
        const childrenList = button.nextElementSibling;

        if (getComputedStyle(childrenList).display === "none") {
            childrenList.style.display = "block";
        }
        else {
            childrenList.style.display = "none";
        }

    });
});