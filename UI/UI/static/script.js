document.addEventListener('DOMContentLoaded', function () {
    // Şifre göster / gizle
    document.querySelectorAll('[data-toggle-password]').forEach(function (button) {
        button.addEventListener('click', function () {
            var input = document.getElementById(button.getAttribute('data-toggle-password'));
            if (!input) return;

            var show = input.type === 'password';
            input.type = show ? 'text' : 'password';
            button.classList.toggle('is-active', show);
            button.setAttribute('aria-pressed', show ? 'true' : 'false');
            button.setAttribute('aria-label', show ? 'Şifreyi gizle' : 'Şifreyi göster');
        });
    });

    // "Yedek Al" butonunda yükleniyor durumu
    document.querySelectorAll('.js-backup-btn').forEach(function (button) {
        button.addEventListener('click', function () {
            if (button.classList.contains('is-loading')) return;

            var label = button.querySelector('.btn-label');
            var original = label ? label.textContent : '';
            var loadingText = button.getAttribute('data-loading-text') || 'Yedek alınıyor...';

            button.classList.add('is-loading');
            if (label) label.textContent = loadingText;

            // İndirme başladıktan sonra butonu eski haline getir
            window.setTimeout(function () {
                button.classList.remove('is-loading');
                if (label) label.textContent = original;
            }, 12000);
        });
    });
});
