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
    const kcetVerdict = document.getElementById("kcetVerdict");
    const kcetResults = document.getElementById("kcetResults");

    function renderKcetVerdict(verdict, alternatives) {
        if (!kcetVerdict) {
            return;
        }
        kcetVerdict.innerHTML = "";
        if (!verdict) {
            return;
        }

        const box = document.createElement("div");
        box.className = "kcet-verdict-box kcet-verdict--" + (verdict.status || "unavailable");

        const headline = document.createElement("h4");
        headline.className = "kcet-verdict-headline";
        headline.textContent = verdict.headline;
        box.appendChild(headline);

        const metaRow = document.createElement("div");
        metaRow.className = "kcet-verdict-meta";
        const metaItems = [
            "Your Rank: " + verdict.rank_display,
            "Category: " + verdict.category,
            "Branch: " + verdict.branch_code,
            "Prev. Year Cutoff: " + verdict.cutoff_display + (verdict.cutoff_year ? " (" + verdict.cutoff_year + (verdict.round_name ? " " + verdict.round_name : "") + ")" : "")
        ];
        metaItems.forEach(function (label) {
            const pill = document.createElement("span");
            pill.className = "kcet-verdict-pill";
            pill.textContent = label;
            metaRow.appendChild(pill);
        });
        box.appendChild(metaRow);

        if (verdict.detail) {
            const detail = document.createElement("p");
            detail.className = "kcet-verdict-detail";
            detail.textContent = verdict.detail;
            box.appendChild(detail);
        }

        if (alternatives && alternatives.length) {
            const altTitle = document.createElement("div");
            altTitle.className = "kcet-alt-title";
            altTitle.textContent = "Suggested Alternative Branches (within your rank):";
            box.appendChild(altTitle);

            const altList = document.createElement("ul");
            altList.className = "kcet-alt-list";
            alternatives.forEach(function (alt) {
                const li = document.createElement("li");
                li.textContent = alt.code + " — " + alt.name + " (Cutoff: " + alt.cutoff_display + ", " + alt.cutoff_meta + ")";
                altList.appendChild(li);
            });
            box.appendChild(altList);
        }

        kcetVerdict.appendChild(box);
    }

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
                if (kcetVerdict) {
                    kcetVerdict.innerHTML = "";
                }

                if (!res.ok) {
                    const errDiv = document.createElement("div");
                    errDiv.className = "alert error";
                    errDiv.textContent = data.error || "Could not load KCET suggestions.";
                    kcetResults.appendChild(errDiv);
                    return;
                }

                renderKcetVerdict(data.verdict, data.alternative_branches || []);

                if (!data.suggestions || !data.suggestions.length) {
                    const emptyP = document.createElement("p");
                    emptyP.className = "document-note";
                    emptyP.textContent = data.verdict && data.verdict.status === "unavailable"
                        ? "No stored cutoff card for this branch at GEC Hassan. Check the verdict above and official KEA cutoffs."
                        : "No matching branches found for the selected filter.";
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
                    rankPill.textContent = branch.cutoff_label || branch.rank_range_label;

                    head.appendChild(codeBadge);
                    head.appendChild(rankPill);

                    const title = document.createElement("h4");
                    title.textContent = branch.name;

                    const fit = document.createElement("p");
                    fit.className = "kcet-fit-badge";
                    if (branch.availability_status === "no") {
                        fit.classList.add("kcet-fit-badge--no");
                    } else if (branch.availability_status === "unavailable") {
                        fit.classList.add("kcet-fit-badge--unavailable");
                    }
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
    // FLOATING BOTTOM-RIGHT CHATBOT WIDGET
    // ==========================================

    const floatingChatToggle = document.getElementById("floatingChatToggle");
    const floatingChatWidget = document.getElementById("floatingChatWidget");
    const floatingChatClose = document.getElementById("floatingChatClose");
    const floatingChatForm = document.getElementById("floatingChatForm");
    const floatingChatInput = document.getElementById("floatingChatInput");
    const floatingChatMessages = document.getElementById("floatingChatMessages");
    const floatingChatSendBtn = document.getElementById("floatingChatSendBtn");

    function setFloatingChatOpen(isOpen) {
        if (!floatingChatWidget || !floatingChatToggle) {
            return;
        }
        floatingChatWidget.hidden = !isOpen;
        floatingChatWidget.setAttribute("aria-hidden", isOpen ? "false" : "true");
        floatingChatToggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
        floatingChatToggle.setAttribute("aria-label", isOpen ? "Minimize chatbot" : "Open chatbot");
        floatingChatToggle.classList.toggle("is-open", isOpen);
        const iconSpan = floatingChatToggle.querySelector(".floating-chat-toggle-icon");
        if (iconSpan) {
            iconSpan.textContent = isOpen ? "✕" : "💬";
        }
        if (isOpen && floatingChatInput) {
            floatingChatInput.focus();
        }
    }

    if (floatingChatToggle && floatingChatWidget) {
        floatingChatToggle.addEventListener("click", function () {
            setFloatingChatOpen(floatingChatWidget.hidden);
        });
    }

    if (floatingChatClose) {
        floatingChatClose.addEventListener("click", function () {
            setFloatingChatOpen(false);
        });
    }

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && floatingChatWidget && !floatingChatWidget.hidden) {
            setFloatingChatOpen(false);
        }
    });

    function appendFloatingMessage(text, sender) {
        if (!floatingChatMessages) {
            return;
        }
        const row = document.createElement("div");
        row.className = "message " + (sender === "user" ? "user-message" : "bot-message");

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = sender === "user" ? "U" : "✦";

        const content = document.createElement("div");
        content.className = "message-content";
        content.textContent = text;

        row.appendChild(avatar);
        row.appendChild(content);
        floatingChatMessages.appendChild(row);
        floatingChatMessages.scrollTop = floatingChatMessages.scrollHeight;
        return row;
    }

    if (floatingChatForm && floatingChatInput && floatingChatMessages) {
        floatingChatForm.addEventListener("submit", async function (event) {
            event.preventDefault();
            const message = floatingChatInput.value.trim();
            if (!message) {
                return;
            }
            appendFloatingMessage(message, "user");
            floatingChatInput.value = "";
            if (floatingChatSendBtn) {
                floatingChatSendBtn.disabled = true;
            }

            const typingRow = appendFloatingMessage("Typing...", "bot");
            try {
                const res = await fetch("/chat", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ message: message })
                });
                const data = await res.json();
                if (typingRow) {
                    typingRow.remove();
                }
                appendFloatingMessage(
                    res.ok ? data.reply : (data.reply || "Unable to process your question."),
                    "bot"
                );
            } catch (_err) {
                if (typingRow) {
                    typingRow.remove();
                }
                appendFloatingMessage("Unable to connect to the server. Please try again.", "bot");
            } finally {
                if (floatingChatSendBtn) {
                    floatingChatSendBtn.disabled = false;
                }
                floatingChatInput.focus();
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

    function setActiveSidebarItem(targetBtn) {
        const items = document.querySelectorAll(".chat-sidebar-item");
        items.forEach(function (item) {
            item.classList.remove("is-active");
        });
        if (targetBtn) {
            targetBtn.classList.add("is-active");
        }
    }

    function readKcetPredictorOptions() {
        const optionsEl = document.getElementById("kcetPredictorOptions");
        if (!optionsEl) {
            return {
                categories: [
                    { value: "GM", label: "GM (General Merit)" },
                    { value: "2A", label: "2A (Category 2A General)" },
                    { value: "2B", label: "2B (Category 2B General)" },
                    { value: "3A", label: "3A (Category 3A General)" },
                    { value: "3B", label: "3B (Category 3B General)" },
                    { value: "SC", label: "SC (Scheduled Caste General)" },
                    { value: "ST", label: "ST (Scheduled Tribe General)" }
                ],
                branches: [
                    { code: "CSE", name: "Computer Science and Engineering" },
                    { code: "AIML", name: "Artificial Intelligence and Machine Learning" },
                    { code: "ECE", name: "Electronics and Communication Engineering" },
                    { code: "EEE", name: "Electrical and Electronics Engineering" },
                    { code: "CE", name: "Civil Engineering" },
                    { code: "ME", name: "Mechanical Engineering" }
                ],
                locations: ["Hassan", "Bengaluru", "Mysuru"]
            };
        }
        try {
            return JSON.parse(optionsEl.textContent || "{}");
        } catch (_err) {
            return { categories: [], branches: [], locations: [] };
        }
    }

    const kcetOptions = readKcetPredictorOptions();
    let predictorCounter = 0;

    function addBotRichMessage(contentNode) {
        const messageRow = document.createElement("div");
        messageRow.className = "message bot-message message--wide";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "✦";

        const content = document.createElement("div");
        content.className = "message-content message-content--rich";
        content.appendChild(contentNode);

        messageRow.appendChild(avatar);
        messageRow.appendChild(content);
        chatMessages.appendChild(messageRow);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return messageRow;
    }

    function createSelectField(id, labelText, items, valueKey, labelKey, includeAllOption) {
        const group = document.createElement("div");
        group.className = "predictor-field";

        const label = document.createElement("label");
        label.setAttribute("for", id);
        label.textContent = labelText;

        const select = document.createElement("select");
        select.id = id;
        select.required = true;

        if (includeAllOption) {
            const allOpt = document.createElement("option");
            allOpt.value = "All";
            allOpt.textContent = "All Locations (Karnataka)";
            select.appendChild(allOpt);
        }

        items.forEach(function (item) {
            const opt = document.createElement("option");
            if (typeof item === "string") {
                opt.value = item;
                opt.textContent = item;
            } else {
                opt.value = item[valueKey];
                opt.textContent = item[labelKey];
            }
            select.appendChild(opt);
        });

        group.appendChild(label);
        group.appendChild(select);
        return { group: group, select: select };
    }

    function buildPredictorTable(rows, columns) {
        const wrap = document.createElement("div");
        wrap.className = "predictor-table-wrap";

        const table = document.createElement("table");
        table.className = "predictor-table";

        const thead = document.createElement("thead");
        const headRow = document.createElement("tr");
        columns.forEach(function (col) {
            const th = document.createElement("th");
            th.textContent = col.header;
            headRow.appendChild(th);
        });
        thead.appendChild(headRow);
        table.appendChild(thead);

        const tbody = document.createElement("tbody");
        rows.forEach(function (row) {
            const tr = document.createElement("tr");
            columns.forEach(function (col) {
                const td = document.createElement("td");
                const rendered = col.render(row);
                if (typeof rendered === "string") {
                    td.textContent = rendered;
                } else {
                    td.appendChild(rendered);
                }
                tr.appendChild(td);
            });
            tbody.appendChild(tr);
        });
        table.appendChild(tbody);
        wrap.appendChild(table);
        return wrap;
    }

    function renderChancePill(label, level) {
        const span = document.createElement("span");
        span.className = "chance-pill chance-pill--" + (level || "estimate");
        span.textContent = label || "Estimate";
        return span;
    }

    function renderPredictorResult(data) {
        const card = document.createElement("div");
        card.className = "predictor-result-card";

        const intro = document.createElement("p");
        intro.className = "predictor-conv-reply";
        intro.textContent = data.conversational_reply;
        card.appendChild(intro);

        const summaryRow = document.createElement("div");
        summaryRow.className = "predictor-summary-pills";
        const summaryItems = [
            "Rank: " + data.input.rank_display,
            "Category: " + data.input.category,
            "Branch: " + data.input.branch_code,
            "Location: " + (data.input.location === "All" ? "All Locations" : data.input.location)
        ];
        summaryItems.forEach(function (text) {
            const pill = document.createElement("span");
            pill.className = "predictor-meta-pill";
            pill.textContent = text;
            summaryRow.appendChild(pill);
        });
        card.appendChild(summaryRow);

        const statusBanner = document.createElement("div");
        statusBanner.className = "predictor-status predictor-status--" + (data.availability_level || "estimate");
        const statusTitle = document.createElement("strong");
        statusTitle.textContent = data.availability_status;
        statusBanner.appendChild(statusTitle);
        card.appendChild(statusBanner);

        const explanation = document.createElement("p");
        explanation.className = "predictor-explanation";
        explanation.textContent = data.explanation;
        card.appendChild(explanation);

        if (data.estimate_notice) {
            const notice = document.createElement("div");
            notice.className = "predictor-estimate-note";
            notice.textContent = "Estimate Notice: " + data.estimate_notice;
            card.appendChild(notice);
        }

        if (data.results && data.results.length) {
            const heading = document.createElement("h4");
            heading.className = "predictor-section-title";
            heading.textContent = "Possible Engineering Colleges (" + data.input.branch_code + ")";
            card.appendChild(heading);

            const tableWrap = buildPredictorTable(data.results, [
                {
                    header: "College",
                    render: function (row) {
                        const cell = document.createElement("div");
                        const name = document.createElement("strong");
                        name.textContent = row.college_name;
                        const meta = document.createElement("div");
                        meta.className = "predictor-subtext";
                        meta.textContent = row.college_type;
                        cell.appendChild(name);
                        cell.appendChild(meta);
                        return cell;
                    }
                },
                { header: "Location", render: function (row) { return row.location; } },
                { header: "Branch", render: function (row) { return row.branch_code; } },
                {
                    header: "Prev. Cutoff (2024)",
                    render: function (row) {
                        const cell = document.createElement("div");
                        const val = document.createElement("span");
                        val.className = "predictor-rank-num";
                        val.textContent = row.cutoff_display;
                        const basis = document.createElement("div");
                        basis.className = "predictor-subtext";
                        basis.textContent = row.basis_label;
                        cell.appendChild(val);
                        cell.appendChild(basis);
                        return cell;
                    }
                },
                {
                    header: "Admission Chance",
                    render: function (row) { return renderChancePill(row.chance_label, row.chance_level); }
                }
            ]);
            card.appendChild(tableWrap);
        }

        if (data.alternatives && data.alternatives.length) {
            const altHeading = document.createElement("h4");
            altHeading.className = "predictor-section-title";
            altHeading.textContent = "Alternative Branches You May Consider";
            card.appendChild(altHeading);

            const altTableWrap = buildPredictorTable(data.alternatives, [
                { header: "College", render: function (row) { return row.college_name; } },
                { header: "Location", render: function (row) { return row.location; } },
                {
                    header: "Branch",
                    render: function (row) {
                        const cell = document.createElement("div");
                        const code = document.createElement("strong");
                        code.textContent = row.branch_code;
                        const name = document.createElement("div");
                        name.className = "predictor-subtext";
                        name.textContent = row.branch_name;
                        cell.appendChild(code);
                        cell.appendChild(name);
                        return cell;
                    }
                },
                {
                    header: "Prev. Cutoff (2024)",
                    render: function (row) {
                        const cell = document.createElement("div");
                        const val = document.createElement("span");
                        val.className = "predictor-rank-num";
                        val.textContent = row.cutoff_display;
                        const basis = document.createElement("div");
                        basis.className = "predictor-subtext";
                        basis.textContent = row.basis_label;
                        cell.appendChild(val);
                        cell.appendChild(basis);
                        return cell;
                    }
                },
                {
                    header: "Chance",
                    render: function (row) { return renderChancePill(row.chance_label, row.chance_level); }
                }
            ]);
            card.appendChild(altTableWrap);
        }

        const disclaimer = document.createElement("p");
        disclaimer.className = "predictor-disclaimer";
        disclaimer.textContent = data.disclaimer;
        card.appendChild(disclaimer);

        const actions = document.createElement("div");
        actions.className = "predictor-result-actions";

        const retryBtn = document.createElement("button");
        retryBtn.type = "button";
        retryBtn.className = "predictor-action-btn predictor-action-btn--primary";
        retryBtn.textContent = "Try Another Rank";
        retryBtn.addEventListener("click", function () {
            openKcetPredictorInChat();
        });

        const backBtn = document.createElement("button");
        backBtn.type = "button";
        backBtn.className = "predictor-action-btn";
        backBtn.textContent = "Back to Chat";
        backBtn.addEventListener("click", function () {
            setActiveSidebarItem(document.getElementById("sidebarChatBtn"));
            userInput.focus();
        });

        actions.appendChild(retryBtn);
        actions.appendChild(backBtn);
        card.appendChild(actions);

        addBotRichMessage(card);
    }

    function openKcetPredictorInChat(skipUserMessage) {
        const predictorSidebarBtn = document.getElementById("sidebarKcetPredictorBtn");
        setActiveSidebarItem(predictorSidebarBtn);

        if (!skipUserMessage) {
            addMessage("KCET Rank Predictor", "user");
        }

        predictorCounter += 1;
        const suffix = String(predictorCounter);

        const card = document.createElement("div");
        card.className = "predictor-card";

        const title = document.createElement("h4");
        title.className = "predictor-title";
        title.textContent = "KCET Rank Predictor";
        card.appendChild(title);

        const promptText = document.createElement("p");
        promptText.className = "predictor-prompt";
        promptText.textContent = "Please share these details so I can estimate possible colleges and branches using previous-year (2024) KCET cutoff data:";
        card.appendChild(promptText);

        const checklist = document.createElement("ul");
        checklist.className = "predictor-checklist";
        [
            "Enter your KCET Rank",
            "Select your Category (GM, 1G, 2A, 2B, 3A, 3B, SC, ST)",
            "Select Engineering Branch (CSE, AIML, ECE, EEE, Civil, Mechanical)",
            "Select preferred college location"
        ].forEach(function (step) {
            const li = document.createElement("li");
            li.textContent = step;
            checklist.appendChild(li);
        });
        card.appendChild(checklist);

        const form = document.createElement("form");
        form.className = "predictor-form";
        form.noValidate = true;

        const grid = document.createElement("div");
        grid.className = "predictor-form-grid";

        const rankGroup = document.createElement("div");
        rankGroup.className = "predictor-field";
        const rankLabel = document.createElement("label");
        rankLabel.setAttribute("for", "predictorRank_" + suffix);
        rankLabel.textContent = "KCET Rank";
        const rankInput = document.createElement("input");
        rankInput.type = "number";
        rankInput.id = "predictorRank_" + suffix;
        rankInput.min = "1";
        rankInput.max = "500000";
        rankInput.placeholder = "e.g., 45000";
        rankInput.required = true;
        rankGroup.appendChild(rankLabel);
        rankGroup.appendChild(rankInput);

        const categoryField = createSelectField(
            "predictorCategory_" + suffix,
            "Category",
            kcetOptions.categories || [],
            "value",
            "label",
            false
        );

        const branchField = createSelectField(
            "predictorBranch_" + suffix,
            "Engineering Branch",
            kcetOptions.branches || [],
            "code",
            "name",
            false
        );

        const locationField = createSelectField(
            "predictorLocation_" + suffix,
            "Preferred College Location",
            kcetOptions.locations || [],
            null,
            null,
            true
        );

        grid.appendChild(rankGroup);
        grid.appendChild(categoryField.group);
        grid.appendChild(branchField.group);
        grid.appendChild(locationField.group);
        form.appendChild(grid);

        const errorBox = document.createElement("div");
        errorBox.className = "predictor-error";
        errorBox.hidden = true;
        form.appendChild(errorBox);

        const submitBtn = document.createElement("button");
        submitBtn.type = "submit";
        submitBtn.className = "predictor-submit-btn";
        submitBtn.textContent = "Predict Colleges & Admission Chances";
        form.appendChild(submitBtn);

        const note = document.createElement("p");
        note.className = "predictor-mini-note";
        note.textContent = "Estimates use stored KCET 2024 reference cutoffs. Always verify the official KEA cutoff before option entry.";
        form.appendChild(note);

        form.addEventListener("submit", async function (event) {
            event.preventDefault();
            errorBox.hidden = true;
            errorBox.textContent = "";

            const rawRank = rankInput.value.trim();
            const parsedRank = parseInt(rawRank, 10);
            if (!rawRank || Number.isNaN(parsedRank) || parsedRank < 1 || parsedRank > 500000) {
                errorBox.textContent = "Please enter a valid KCET rank between 1 and 5,00,000.";
                errorBox.hidden = false;
                rankInput.focus();
                return;
            }

            const payload = {
                rank: parsedRank,
                category: categoryField.select.value,
                branch: branchField.select.value,
                location: locationField.select.value
            };

            submitBtn.disabled = true;
            submitBtn.textContent = "Checking KCET 2024 Cutoffs...";

            addMessage(
                "Rank: " + parsedRank.toLocaleString("en-IN") +
                " | Category: " + payload.category +
                " | Branch: " + payload.branch +
                " | Location: " + (payload.location === "All" ? "All Locations" : payload.location),
                "user"
            );
            showTyping();

            try {
                const res = await fetch("/api/kcet-predict", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });
                const data = await res.json();
                removeTyping();

                if (!res.ok) {
                    errorBox.textContent = data.error || "Unable to calculate prediction.";
                    errorBox.hidden = false;
                    addMessage(data.error || "Please check your details and try again.", "bot");
                    return;
                }

                renderPredictorResult(data);
            } catch (_err) {
                removeTyping();
                errorBox.textContent = "Unable to connect to the server. Please try again.";
                errorBox.hidden = false;
                addMessage("Unable to connect to the server for KCET prediction. Please try again.", "bot");
            } finally {
                submitBtn.disabled = false;
                submitBtn.textContent = "Predict Colleges & Admission Chances";
            }
        });

        card.appendChild(form);
        addBotRichMessage(card);
        rankInput.focus();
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

        const lowerMsg = message.toLowerCase();
        const wantsPredictor = /\b(kcet rank predictor|rank predictor|predict rank|predict my rank|college predictor|predict kcet)\b/.test(lowerMsg);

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
                if (wantsPredictor) {
                    openKcetPredictorInChat(true);
                }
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
            if (!wantsPredictor) {
                userInput.focus();
            }
        }
    }

    chatForm.addEventListener("submit", function (event) {
        event.preventDefault();
        sendChatMessage(userInput.value);
    });

    suggestionChips.forEach(function (chip) {
        chip.addEventListener("click", function () {
            if (chip.id === "chipKcetPredictor") {
                openKcetPredictorInChat();
                return;
            }
            const prompt = chip.dataset.prompt || chip.textContent;
            setActiveSidebarItem(document.getElementById("sidebarChatBtn"));
            sendChatMessage(prompt);
        });
    });

    const sidebarChatBtn = document.getElementById("sidebarChatBtn");
    const sidebarKcetPredictorBtn = document.getElementById("sidebarKcetPredictorBtn");
    const openPredictorHeaderBtn = document.getElementById("openPredictorHeaderBtn");
    const sidebarPromptBtns = document.querySelectorAll("[data-sidebar-prompt]");

    if (sidebarChatBtn) {
        sidebarChatBtn.addEventListener("click", function () {
            setActiveSidebarItem(sidebarChatBtn);
            userInput.focus();
        });
    }

    if (sidebarKcetPredictorBtn) {
        sidebarKcetPredictorBtn.addEventListener("click", function () {
            openKcetPredictorInChat();
        });
    }

    if (openPredictorHeaderBtn) {
        openPredictorHeaderBtn.addEventListener("click", function () {
            openKcetPredictorInChat();
        });
    }

    sidebarPromptBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
            setActiveSidebarItem(btn);
            sendChatMessage(btn.dataset.sidebarPrompt || btn.textContent);
        });
    });

    if (newChatBtn) {
        newChatBtn.addEventListener("click", function () {
            chatMessages.innerHTML = "";
            setActiveSidebarItem(sidebarChatBtn);
            addMessage(
                "Hello! Welcome to Government Engineering College Hassan. " +
                "I am your college virtual assistant. You can ask me about " +
                "KCET Rank Predictor, KCET branch suggestions, hackathons, college placements, " +
                "latest notices, complaint notifications, and winner achievements. " +
                "How can I help you today?",
                "bot"
            );
            userInput.focus();
        });
    }

});
