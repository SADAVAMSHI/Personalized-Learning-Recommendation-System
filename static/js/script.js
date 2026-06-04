document.addEventListener("DOMContentLoaded", () => {

    // =========================
    // FORM ANIMATION
    // =========================

    const formGroups = document.querySelectorAll(".form-group");

    formGroups.forEach((group, index) => {

        group.style.opacity = "0";

        group.style.transform = "translateY(30px)";

        setTimeout(() => {

            group.style.transition = "0.6s ease";

            group.style.opacity = "1";

            group.style.transform = "translateY(0)";

        }, index * 100);

    });

    // =========================
    // BUTTON LOADING EFFECT
    // =========================

    const form = document.querySelector("form");

    const submitBtn = document.querySelector(".submit-btn");

    form.addEventListener("submit", () => {

        submitBtn.innerHTML =
            "Generating Recommendations...";

        submitBtn.disabled = true;

        submitBtn.style.opacity = "0.8";

    });

    // =========================
    // INPUT FOCUS EFFECT
    // =========================

    const inputs =
        document.querySelectorAll("input, select");

    inputs.forEach(input => {

        input.addEventListener("focus", () => {

            input.style.transform = "scale(1.02)";

        });

        input.addEventListener("blur", () => {

            input.style.transform = "scale(1)";

        });

    });

    // =========================
    // SMOOTH SCROLL TO RESULTS
    // =========================

    const resultsCard =
        document.querySelector(".results-card");

    if (resultsCard) {

        setTimeout(() => {

            resultsCard.scrollIntoView({

                behavior: "smooth"

            });

        }, 500);

    }

    // =========================
    // STATS COUNTER ANIMATION
    // =========================

    const counters =
        document.querySelectorAll(".stat-card h2");

    counters.forEach(counter => {

        const updateCounter = () => {

            const target =
                +counter.innerText.replace("+", "");

            let count = 0;

            const increment = target / 50;

            const interval = setInterval(() => {

                count += increment;

                if (count >= target) {

                    counter.innerText = target + "+";

                    clearInterval(interval);

                } else {

                    counter.innerText =
                        Math.ceil(count) + "+";
                }

            }, 30);

        };

        updateCounter();

    });

});