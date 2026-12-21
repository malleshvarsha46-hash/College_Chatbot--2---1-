document.addEventListener("DOMContentLoaded", function () {

    const chatForm = document.getElementById("chatForm");
    const userInput = document.getElementById("userInput");
    const chatMessages = document.getElementById("chatMessages");
    const newChatBtn = document.getElementById("newChatBtn");
    const sendBtn = document.getElementById("sendBtn");
    const suggestionChips = document.querySelectorAll(".suggestion-chip");

    // ==========================================
    // NOTICE TICKER BAR
    // ==========================================

    const noticeTicker = document.getElementById("noticeTicker");
    const dismissNoticeBar = document.getElementById("dismissNoticeBar");
    const prevTickerBtn = document.getElementById("prevTickerBtn");
    const nextTickerBtn = document.getElementById("nextTickerBtn");
    const tickerSlides = document.querySelectorAll(".ticker-slide");

    let activeSlideIndex = 0;

    function showSlide(index) {
        if (!tickerSlides.length) {
            return;
        }
        tickerSlides[activeSlideIndex].classList.remove("is-active");
        activeSlideIndex = (index + tickerSlides.length) % tickerSlides.length;
        tickerSlides[activeSlideIndex].classList.add("is-active");
    }

    if (prevTickerBtn && nextTickerBtn && tickerSlides.length > 1) {
        prevTickerBtn.addEventListener("click", function () {
            showSlide(activeSlideIndex - 1);
        });
        nextTickerBtn.addEventListener("click", function () {
            showSlide(activeSlideIndex + 1);
        });
    }

    if (dismissNoticeBar && noticeTicker) {
        dismissNoticeBar.addEventListener("click", function () {
            noticeTicker.hidden = true;
        });
    }

    // ==========================================
    // PHOTO SHOWCASE SLIDER (CAROUSEL)
    // ==========================================

    const photoSlider = document.getElementById("photoSlider");
    const carouselSlides = document.querySelectorAll("[data-carousel-slide]");
    const carouselDots = document.querySelectorAll("[data-slider-dot]");
    const sliderPrev = document.getElementById("sliderPrev");
    const sliderNext = document.getElementById("sliderNext");

    let currentCarouselIdx = 0;
    let sliderTimer = null;

    function setCarouselSlide(index) {
        if (!carouselSlides.length) {
            return;
        }
        carouselSlides[currentCarouselIdx].classList.remove("is-active");
        if (carouselDots[currentCarouselIdx]) {
            carouselDots[currentCarouselIdx].classList.remove("is-active");
        }
        currentCarouselIdx = (index + carouselSlides.length) % carouselSlides.length;
        carouselSlides[currentCarouselIdx].classList.add("is-active");
        if (carouselDots[currentCarouselIdx]) {
            carouselDots[currentCarouselIdx].classList.add("is-active");
        }
    }

    function startSliderAutoplay() {
        if (carouselSlides.length <= 1) {
            return;
        }
        stopSliderAutoplay();
        sliderTimer = window.setInterval(function () {
            setCarouselSlide(currentCarouselIdx + 1);
        }, 4500);
    }

    function stopSliderAutoplay() {
        if (sliderTimer !== null) {
            window.clearInterval(sliderTimer);
            sliderTimer = null;
        }
    }

    if (photoSlider && carouselSlides.length > 1) {
        if (sliderPrev) {
            sliderPrev.addEventListener("click", function () {
                setCarouselSlide(currentCarouselIdx - 1);
                startSliderAutoplay();
            });
        }
        if (sliderNext) {
            sliderNext.addEventListener("click", function () {
                setCarouselSlide(currentCarouselIdx + 1);
                startSliderAutoplay();
            });
        }
        carouselDots.forEach(function (dot) {
            dot.addEventListener("click", function () {
                const idx = parseInt(dot.dataset.sliderDot || "0", 10);
                setCarouselSlide(idx);
                startSliderAutoplay();
            });
        });

        photoSlider.addEventListener("mouseenter", stopSliderAutoplay);
        photoSlider.addEventListener("mouseleave", startSliderAutoplay);
        photoSlider.addEventListener("focusin", stopSliderAutoplay);
        photoSlider.addEventListener("focusout", startSliderAutoplay);

        startSliderAutoplay();
    }

    // ==========================================
    // WINNER LIGHTBOX MODAL
    // ==========================================

    const winnerModal = document.getElementById("winnerModal");
    const winnerModalBackdrop = document.getElementById("winnerModalBackdrop");
    const winnerModalClose = document.getElementById("winnerModalClose");
    const winnerTriggers = document.querySelectorAll("[data-winner-trigger]");

    const modalWinnerImg = document.getElementById("modalWinnerImg");
    const modalWinnerCategory = document.getElementById("modalWinnerCategory");
    const modalWinnerDate = document.getElementById("modalWinnerDate");
    const modalWinnerTitle = document.getElementById("modalWinnerTitle");
    const modalWinnerPerson = document.getElementById("modalWinnerPerson");
    const modalWinnerEvent = document.getElementById("modalWinnerEvent");
    const modalWinnerDesc = document.getElementById("modalWinnerDesc");

    function closeWinnerModal() {
        if (!winnerModal) {
            return;
        }
        winnerModal.hidden = true;
        winnerModal.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
    }

    function openWinnerModal(trigger) {
        if (!winnerModal) {
            return;
        }
        modalWinnerImg.src = trigger.dataset.image || "";
        modalWinnerImg.alt = trigger.dataset.title || "Winner achievement photo";
        modalWinnerCategory.textContent = trigger.dataset.category || "";
        modalWinnerDate.textContent = trigger.dataset.date || "";
        modalWinnerTitle.textContent = trigger.dataset.title || "";
        modalWinnerPerson.textContent = trigger.dataset.winnerName ? "🏆 " + trigger.dataset.winnerName : "";
        modalWinnerEvent.textContent = trigger.dataset.event || "";
        modalWinnerDesc.textContent = trigger.dataset.description || "";

        winnerModal.hidden = false;
        winnerModal.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
        winnerModalClose.focus();
    }

    winnerTriggers.forEach(function (trigger) {
        trigger.addEventListener("click", function () {
            openWinnerModal(trigger);
        });
    });

    if (winnerModalClose) {
        winnerModalClose.addEventListener("click", closeWinnerModal);
    }
    if (winnerModalBackdrop) {
        winnerModalBackdrop.addEventListener("click", closeWinnerModal);
    }

    // ==========================================
    // EVENT DETAIL POP-UP & FEATURED EVENT POP-UP
    // ==========================================

    const eventModal = document.getElementById("eventModal");
    const eventModalBackdrop = document.getElementById("eventModalBackdrop");
    const eventModalClose = document.getElementById("eventModalClose");
    const eventTriggers = document.querySelectorAll("[data-event-trigger]");

    const modalEventCategory = document.getElementById("modalEventCategory");
    const modalEventMonth = document.getElementById("modalEventMonth");
    const modalEventTitle = document.getElementById("modalEventTitle");
    const modalEventSummary = document.getElementById("modalEventSummary");
    const modalEventHighlights = document.getElementById("modalEventHighlights");
    const eventModalNoticeLink = document.getElementById("eventModalNoticeLink");
    const eventModalHackathonLink = document.getElementById("eventModalHackathonLink");

    function closeEventModal() {
        if (!eventModal) {
            return;
        }
        eventModal.hidden = true;
        eventModal.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
    }

    function openEventModal(trigger) {
        if (!eventModal) {
            return;
        }
        modalEventCategory.textContent = trigger.dataset.eventCategory || "Event";
        modalEventMonth.textContent = trigger.dataset.eventMonth || "";
        modalEventTitle.textContent = trigger.dataset.eventTitle || "";
        modalEventSummary.textContent = trigger.dataset.eventSummary || "";

        modalEventHighlights.innerHTML = "";
        const rawHighlights = trigger.dataset.eventHighlights || "";
        rawHighlights.split("||").forEach(function (item) {
            const text = item.trim();
            if (!text) {
                return;
            }
            const li = document.createElement("li");
            li.textContent = text;
            modalEventHighlights.appendChild(li);
        });

        eventModal.hidden = false;
        eventModal.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
        eventModalClose.focus();
    }

    eventTriggers.forEach(function (trigger) {
        trigger.addEventListener("click", function () {
            openEventModal(trigger);
        });
    });

    if (eventModalClose) {
        eventModalClose.addEventListener("click", closeEventModal);
    }
    if (eventModalBackdrop) {
        eventModalBackdrop.addEventListener("click", closeEventModal);
    }
    if (eventModalNoticeLink) {
        eventModalNoticeLink.addEventListener("click", closeEventModal);
    }
    if (eventModalHackathonLink) {
        eventModalHackathonLink.addEventListener("click", closeEventModal);
    }

    const featuredEventPopup = document.getElementById("featuredEventPopup");
    const featuredEventBackdrop = document.getElementById("featuredEventBackdrop");
    const featuredEventClose = document.getElementById("featuredEventClose");
    const openFeaturedEventPopupBtn = document.getElementById("openFeaturedEventPopup");
    const featuredPopupEventsBtn = document.getElementById("featuredPopupEventsBtn");
    const featuredPopupWinnersBtn = document.getElementById("featuredPopupWinnersBtn");

    function openFeaturedPopup() {
        if (!featuredEventPopup) {
            return;
        }
        featuredEventPopup.hidden = false;
        featuredEventPopup.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
        if (featuredEventClose) {
            featuredEventClose.focus();
        }
    }

    function closeFeaturedPopup() {
        if (!featuredEventPopup) {
            return;
        }
        featuredEventPopup.hidden = true;
        featuredEventPopup.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
        try {
            window.sessionStorage.setItem("gec_event_popup_seen", "1");
        } catch (_err) {
            // Ignore storage errors in restricted environments
        }
    }

    if (featuredEventPopup) {
        let alreadySeen = false;
        try {
            alreadySeen = window.sessionStorage.getItem("gec_event_popup_seen") === "1";
        } catch (_err) {
            alreadySeen = false;
        }

        if (!alreadySeen) {
            window.setTimeout(openFeaturedPopup, 900);
        }

        if (featuredEventClose) {
            featuredEventClose.addEventListener("click", closeFeaturedPopup);
        }
        if (featuredEventBackdrop) {
            featuredEventBackdrop.addEventListener("click", closeFeaturedPopup);
        }
        if (featuredPopupEventsBtn) {
            featuredPopupEventsBtn.addEventListener("click", closeFeaturedPopup);
        }
        if (featuredPopupWinnersBtn) {
            featuredPopupWinnersBtn.addEventListener("click", closeFeaturedPopup);
        }
    }

    if (openFeaturedEventPopupBtn) {
        openFeaturedEventPopupBtn.addEventListener("click", openFeaturedPopup);
    }

    document.addEventListener("keydown", function (event) {
        if (event.key !== "Escape") {
            return;
        }
        if (winnerModal && !winnerModal.hidden) {
            closeWinnerModal();
        }
        if (eventModal && !eventModal.hidden) {
            closeEventModal();
        }
        if (featuredEventPopup && !featuredEventPopup.hidden) {
            closeFeaturedPopup();
        }
    });

    // ==========================================
    // KCET SUGGESTION INTERACTIVE HELPER
    // ==========================================

    const kcetSuggestForm = document.getElementById("kcetSuggestForm");
    const kcetResults = document.getElementById("kcetResults");

    if (kcetSuggestForm && kcetResults) {
        kcetSuggestForm.addEventListener("submit", async function (event) {
            event.preventDefault();
            const rankVal = document.getElementById("kcetRank").value.trim();
            const interestVal = document.getElementById("kcetInterest").value;
            const categoryVal = document.getElementById("kcetCategory").value;

            const params = new URLSearchParams({
                interest: interestVal,
                category: categoryVal
            });
            if (rankVal) {
                params.set("rank", rankVal);
            }

            try {
                const res = await fetch("/api/kcet-suggest?" + params.toString());
                const data = await res.json();
                kcetResults.innerHTML = "";

                if (!res.ok) {
                    const errDiv = document.createElement("div");
                    errDiv.className = "alert error";
                    errDiv.textContent = data.error || "Could not load KCET suggestions.";
                    kcetResults.appendChild(errDiv);
                    return;
                }

                if (!data.suggestions || !data.suggestions.length) {
                    const emptyP = document.createElement("p");
                    emptyP.className = "document-note";
                    emptyP.textContent = "No matching branches found for the selected filter.";
                    kcetResults.appendChild(emptyP);
                    return;
                }

                data.suggestions.forEach(function (branch) {
                    const card = document.createElement("div");
                    card.className = "kcet-branch-item";

                    const head = document.createElement("div");
                    head.className = "kcet-branch-head";

                    const codeBadge = document.createElement("span");
                    codeBadge.className = "dept-code";
                    codeBadge.textContent = branch.code;

                    const rankPill = document.createElement("span");
                    rankPill.className = "kcet-rank-pill";
                    rankPill.textContent = branch.rank_range_label;

                    head.appendChild(codeBadge);
                    head.appendChild(rankPill);

                    const title = document.createElement("h4");
                    title.textContent = branch.name;

                    const fit = document.createElement("p");
                    fit.className = "kcet-fit-badge";
                    fit.textContent = branch.fit_label;

                    const focus = document.createElement("p");
                    focus.textContent = branch.career_focus;

                    card.appendChild(head);
                    card.appendChild(title);
                    card.appendChild(fit);
                    card.appendChild(focus);
                    kcetResults.appendChild(card);
                });
            } catch (_err) {
                kcetResults.innerHTML = "";
                const errDiv = document.createElement("div");
                errDiv.className = "alert error";
                errDiv.textContent = "Unable to connect to server for KCET suggestions.";
                kcetResults.appendChild(errDiv);
            }
        });
    }

    // ==========================================
    // COMPLAINT NOTIFICATION & STATUS TRACKER
    // ==========================================

    const complaintTrackerForm = document.getElementById("complaintTrackerForm");
    const complaintTrackerResults = document.getElementById("complaintTrackerResults");

    if (complaintTrackerForm && complaintTrackerResults) {
        complaintTrackerForm.addEventListener("submit", async function (event) {
            event.preventDefault();
            const codeVal = document.getElementById("trackCodeInput").value.trim();
            const emailVal = document.getElementById("trackEmailInput").value.trim();

            const params = new URLSearchParams();
            if (codeVal) {
                params.set("tracking_code", codeVal);
            }
            if (emailVal) {
                params.set("email", emailVal);
            }

            try {
                const res = await fetch("/api/complaint-status?" + params.toString());
                const data = await res.json();
                complaintTrackerResults.innerHTML = "";

                if (!res.ok) {
                    const errDiv = document.createElement("div");
                    errDiv.className = "alert error";
                    errDiv.textContent = data.error || "Unable to fetch complaint status.";
                    complaintTrackerResults.appendChild(errDiv);
                    return;
                }

                if (!data.complaints || !data.complaints.length) {
                    const emptyDiv = document.createElement("div");
                    emptyDiv.className = "tracker-empty";
                    emptyDiv.textContent = "No matching complaints found. Double-check your Tracking ID or email.";
                    complaintTrackerResults.appendChild(emptyDiv);
                    return;
                }

                data.complaints.forEach(function (item) {
                    const box = document.createElement("div");
                    box.className = "tracker-item";

                    const header = document.createElement("div");
                    header.className = "tracker-item-header";

                    const idEl = document.createElement("strong");
                    idEl.textContent = item.tracking_code + " • " + item.category;

                    const statusBadge = document.createElement("span");
                    statusBadge.className =
                        "status-pill " +
                        (item.status === "Resolved" ? "status-pill--active" : "status-pill--hidden");
                    statusBadge.textContent = item.status;

                    header.appendChild(idEl);
                    header.appendChild(statusBadge);
                    box.appendChild(header);

                    if (item.admin_note) {
                        const noteEl = document.createElement("p");
                        noteEl.className = "tracker-note";
                        noteEl.textContent = "Admin Remark: " + item.admin_note;
                        box.appendChild(noteEl);
                    }

                    if (item.notifications && item.notifications.length) {
                        const logList = document.createElement("ul");
                        logList.className = "tracker-log-list";
                        item.notifications.forEach(function (log) {
                            const li = document.createElement("li");
                            li.textContent = "[" + log.created_at + "] " + log.message;
                            logList.appendChild(li);
                        });
                        box.appendChild(logList);
                    }

                    complaintTrackerResults.appendChild(box);
                });
            } catch (_err) {
                complaintTrackerResults.innerHTML = "";
                const errDiv = document.createElement("div");
                errDiv.className = "alert error";
                errDiv.textContent = "Unable to connect to server to check complaint status.";
                complaintTrackerResults.appendChild(errDiv);
            }
        });
    }

    // ==========================================
    // CHATBOT INTERACTION
    // ==========================================

    if (!chatForm || !userInput || !chatMessages) {
        return;
    }

    function addMessage(message, sender) {
        const messageRow = document.createElement("div");
        messageRow.className =
            "message " +
            (sender === "user" ? "user-message" : "bot-message");

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = sender === "user" ? "U" : "✦";

        const content = document.createElement("div");
        content.className = "message-content";
        // Safe text output. User input is never treated as HTML.
        content.textContent = message;

        messageRow.appendChild(avatar);
        messageRow.appendChild(content);
        chatMessages.appendChild(messageRow);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        return messageRow;
    }

    function showTyping() {
        const typing = document.createElement("div");
        typing.className = "message bot-message";
        typing.id = "typingIndicator";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "✦";

        const content = document.createElement("div");
        content.className = "message-content";
        content.textContent = "Typing...";

        typing.appendChild(avatar);
        typing.appendChild(content);
        chatMessages.appendChild(typing);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function removeTyping() {
        const typing = document.getElementById("typingIndicator");
        if (typing) {
            typing.remove();
        }
    }

    async function sendChatMessage(rawMessage) {
        const message = rawMessage.trim();
        if (!message) {
            return;
        }

        addMessage(message, "user");
        userInput.value = "";
        sendBtn.disabled = true;
        showTyping();

        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();
            removeTyping();

            if (!response.ok) {
                addMessage(
                    data.reply || "Unable to process your question.",
                    "bot"
                );
            } else {
                addMessage(data.reply, "bot");
            }
        } catch (error) {
            removeTyping();
            addMessage(
                "Unable to connect to the server. Please try again.",
                "bot"
            );
            console.error("Chat error:", error);
        } finally {
            sendBtn.disabled = false;
            userInput.focus();
        }
    }

    chatForm.addEventListener("submit", function (event) {
        event.preventDefault();
        sendChatMessage(userInput.value);
    });

    suggestionChips.forEach(function (chip) {
        chip.addEventListener("click", function () {
            const prompt = chip.dataset.prompt || chip.textContent;
            sendChatMessage(prompt);
        });
    });

    if (newChatBtn) {
        newChatBtn.addEventListener("click", function () {
            chatMessages.innerHTML = "";
            addMessage(
                "Hello! Welcome to Government Engineering College Hassan. " +
                "I am your college virtual assistant. You can ask me about " +
                "KCET branch suggestions, hackathons, college placements, " +
                "latest notices, complaint notifications, and winner achievements. " +
                "How can I help you today?",
                "bot"
            );
            userInput.focus();
        });
    }

});
