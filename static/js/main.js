// Interactivity for Ticketra
document.addEventListener('DOMContentLoaded', () => {
    const navbar = document.querySelector('.navbar');
    
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.style.padding = '1rem 5%';
            navbar.style.background = 'rgba(10, 10, 11, 0.95)';
        } else {
            navbar.style.padding = '1.5rem 5%';
            navbar.style.background = 'rgba(10, 10, 11, 0.8)';
        }
    });

    // Genre Filtering
    const filterBtns = document.querySelectorAll('.filter-btn');
    const movieCards = document.querySelectorAll('.movie-card');

    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            // Update active button
            filterBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const genre = btn.getAttribute('data-genre');

            movieCards.forEach(card => {
                if (genre === 'all') {
                    card.style.display = 'block';
                    card.style.animation = 'fadeInUp 0.5s ease forwards';
                } else {
                    const cardGenres = card.getAttribute('data-genres') || '';
                    if (cardGenres.toLowerCase().includes(genre.toLowerCase())) {
                        card.style.display = 'block';
                        card.style.animation = 'fadeInUp 0.5s ease forwards';
                    } else {
                        card.style.display = 'none';
                    }
                }
            });
        });
    });

    // Search Filtering
    const searchInput = document.querySelector('.nav-search input');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            const term = e.target.value.toLowerCase();
            
            movie_grid_filtering(term);
        });
    }

    function movie_grid_filtering(term) {
        movieCards.forEach(card => {
            const title = card.querySelector('h3').textContent.toLowerCase();
            const genre = card.getAttribute('data-genres').toLowerCase();
            
            if (title.includes(term) || genre.includes(term)) {
                card.style.display = 'block';
                card.style.animation = 'fadeInUp 0.5s ease forwards';
            } else {
                card.style.display = 'none';
            }
        });
    }

    // Micro-animations for buttons
    const allBtns = document.querySelectorAll('.btn-primary, .btn-book, .filter-btn');
    allBtns.forEach(btn => {
        btn.addEventListener('mouseenter', () => {
            btn.style.transform = 'translateY(-2px) scale(1.02)';
        });
        btn.addEventListener('mouseleave', () => {
            btn.style.transform = 'translateY(0) scale(1)';
        });
        btn.addEventListener('mousedown', () => {
            btn.style.transform = 'translateY(1px) scale(0.98)';
        });
        btn.addEventListener('mouseup', () => {
            btn.style.transform = 'translateY(-2px) scale(1.02)';
        });
    });

    // E-Ticket Modal Handling
    const ticketModal = document.getElementById('ticket-modal');
    const viewTicketBtns = document.querySelectorAll('.view-eticket');
    const closeTicket = document.getElementById('close-ticket');

    if (ticketModal && viewTicketBtns.length > 0) {
        viewTicketBtns.forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                
                // Populate modal data
                document.getElementById('modal-movie-title').textContent = btn.getAttribute('data-movie');
                document.getElementById('modal-seats').textContent = btn.getAttribute('data-seats');
                document.getElementById('modal-time').textContent = btn.getAttribute('data-time');
                document.getElementById('modal-ticket-id').textContent = btn.getAttribute('data-id');
                
                ticketModal.classList.add('active');
            });
        });

        if (closeTicket) {
            closeTicket.addEventListener('click', () => {
                ticketModal.classList.remove('active');
            });
        }

        window.addEventListener('click', (e) => {
            if (e.target === ticketModal) {
                ticketModal.classList.remove('active');
            }
        });
    }

    // Scroll Reveal Animation
    const revealElements = () => {
        const elements = document.querySelectorAll('.movie-card, .promo-card, .section-title, .detail-info, .ticket-card');
        elements.forEach(el => {
            const elementTop = el.getBoundingClientRect().top;
            const windowHeight = window.innerHeight;
            if (elementTop < windowHeight - 50) {
                el.style.opacity = '1';
                el.style.transform = 'translateY(0)';
            }
        });
    };

    // Initial styles for reveal
    document.querySelectorAll('.movie-card, .promo-card, .ticket-card').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        el.style.transition = 'opacity 0.8s ease, transform 0.8s ease';
    });

    window.addEventListener('scroll', revealElements);
    revealElements(); // Initial check
});

function togglePassword(inputId, button) {
    const input = document.getElementById(inputId);
    const icon = button.querySelector('svg');
    
    if (input.type === 'password') {
        input.type = 'text';
        icon.innerHTML = '<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line>';
    } else {
        input.type = 'password';
        icon.innerHTML = '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>';
    }
}
