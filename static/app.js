// LokSetu AI Frontend Application Controller

const state = {
  lang: "en",
  activeTab: "marketplace",
  productsLive: [],
  hiddenDraftsCount: 0,
  artisanListings: [],
  craftFilter: "ALL",
  searchQuery: "",
  portalMode: "self",
  session: {
    verified: false,
    phone: "9823011223",
    mode: "self",
    artisan_name: "Sunita Tai",
    upi_id: "sunitatai@okicici",
    sahayak_name: "",
    village: "Seloo, Wardha",
    assisted_by_gaon_sahayak: false
  },
  aiDetection: null,
  aiSahayak: null,
  capturedImageData: null,
  uploadedFile: null,
  webcamStream: null,
  speechRecognition: null,
  isListening: false,
  liveInterimTranscript: "",
  speechFinalHandled: false,
  wavRecorder: null,
  isSpeakingTts: false,
  ttsSessionId: 0,
  ttsPauseTimer: null,
  ttsAudio: null,
  ttsAudioUrl: null,
  streamTimer: null,
  lastSpokenInput: "",
  checkoutProduct: null,
  carouselIndex: {},
  lightbox: {
    images: [],
    index: 0,
    product: null,
    zoomed: false
  }
};

const CRAFT_DEFAULT_PHOTO = {
  "Wardha Bamboo Crafts": "/static/products/wardha_bamboo.jpg",
  "Nagpur Orange Products": "/static/products/nagpur_oranges.jpg",
  "Bhandara Karvati Kathi Sarees": "/static/products/bhandara_karvati_saree.jpg",
  "Nagpur Handloom": "/static/products/nagpur_handloom.jpg",
  "Maharashtra Warli Paintings": "/static/products/warli_painting.jpg"
};

function t(key) {
  const dict = window.LOKSETU_I18N[state.lang] || window.LOKSETU_I18N.en;
  return dict[key] || window.LOKSETU_I18N.en[key] || key;
}

function escapeHtml(val) {
  return String(val ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function safeMediaUrl(url) {
  const s = String(url || "").trim();
  if (/^(\/(static|media|qr_codes)\/|data:image\/(png|jpeg|jpg|webp|gif);base64,)/i.test(s)) {
    return escapeHtml(s);
  }
  return "/static/products/wardha_bamboo.jpg";
}

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.remove("show"), 3600);
}

function openModal(id) {
  document.getElementById(id).classList.add("open");
}

window.closeModal = function (id) {
  document.getElementById(id).classList.remove("open");
};

// ==================== 6-LANGUAGE UI SWITCHER ====================
function applyLanguage(lang) {
  if (!window.LOKSETU_I18N[lang]) return;
  state.lang = lang;

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === lang);
  });

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });

  document.getElementById("micLangTag").textContent = t("speechCode");
  const statusEl = document.getElementById("micStatusText");
  if (statusEl && !state.isListening) {
    statusEl.textContent = t("micIdleHint");
  }
  const speakBtn = document.getElementById("btnSpeakReply");
  if (speakBtn && !state.isSpeakingTts) {
    speakBtn.textContent = t("listenReplyBtn");
  }
  renderSessionBadge();
  renderMarketplace();
  renderArtisanDashboard();
  if (state.aiDetection) {
    refreshAiSahayakOnly();
  }
}

// ==================== TAB & MOSAIC NAVIGATION ====================
window.switchTab = function switchTab(tabName) {
  state.activeTab = tabName;
  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
  });
  document.querySelectorAll(".view-section").forEach((sec) => {
    sec.classList.toggle("active", sec.id === `view-${tabName}`);
  });
  if (tabName === "marketplace") loadMarketplaceProducts();
  if (tabName === "artisan-portal") loadArtisanDashboard();
};

window.jumpToCraftFilter = function (craft) {
  window.switchTab("marketplace");
  state.craftFilter = craft;
  document.querySelectorAll("#craftFilterRow .chip").forEach((c) => {
    c.classList.toggle("active", c.dataset.craft === craft);
  });
  renderMarketplace();
  document.getElementById("view-marketplace").scrollIntoView({ behavior: "smooth", block: "start" });
};

// ==================== BUYER MARKETPLACE ====================
async function loadMarketplaceProducts() {
  try {
    const res = await fetch("/api/products?scope=live");
    const data = await res.json();
    state.productsLive = data.products || [];
    state.hiddenDraftsCount = data.hidden_drafts_count || 0;
    document.getElementById("liveCountNum").textContent = state.productsLive.length;
    document.getElementById("draftHiddenNum").textContent = state.hiddenDraftsCount;
    renderMarketplace();
  } catch (err) {
    console.error("Failed to load marketplace:", err);
  }
}

function initialsOf(name) {
  return (name || "LS")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((s) => s[0].toUpperCase())
    .join("");
}

function renderMarketplace() {
  const grid = document.getElementById("marketplaceGrid");
  const q = state.searchQuery.trim().toLowerCase();

  const items = state.productsLive.filter((p) => {
    if (state.craftFilter !== "ALL" && p.craft_type !== state.craftFilter) return false;
    if (!q) return true;
    const hay = `${p.craft_type} ${p.english_title} ${p.artisan_name} ${p.gi_reference} ${p.original_boli} ${p.village || ""}`.toLowerCase();
    return hay.includes(q);
  });

  if (items.length === 0) {
    grid.innerHTML = `<div class="card" style="grid-column:1/-1;text-align:center;padding:36px;color:var(--muted);">${t("emptyMarketplace")}</div>`;
    return;
  }

  grid.innerHTML = items.map((p) => {
    const pricing = p.pricing || {};
    const trader = pricing.trader_payout || 0;
    const direct = pricing.recommended_direct_price || 0;
    const online = pricing.online_retail_benchmark || 0;
    const uplift = pricing.profit_uplift_pct || 0;
    const buyerSaves = online > 0 ? Math.round(((online - direct) / online) * 100) : 0;

    const traderPct = online > 0 ? Math.min(80, Math.round((trader / online) * 100)) : 35;
    const fairExtraPct = online > 0 ? Math.max(12, Math.min(100 - traderPct, Math.round(((direct - trader) / online) * 100))) : 45;

    const pid = escapeHtml(p.product_id);
    const title = escapeHtml(p.english_title);
    const photoSrc = p.product_image_url || CRAFT_DEFAULT_PHOTO[p.craft_type] || "/media/live_captured_product.jpg";
    const images = Array.isArray(p.product_images) && p.product_images.length > 0 ? p.product_images : [photoSrc];
    const activeSlide = (state.carouselIndex[p.product_id] || 0) % images.length;
    const hasCarousel = images.length > 1;

    const mediaInner = hasCarousel
      ? `<div class="carousel-track" id="track-${pid}" style="transform:translateX(-${activeSlide * 100}%);">
           ${images.map((src, idx) => `<div class="carousel-slide"><img src="${safeMediaUrl(src)}" alt="${title} (${idx + 1})" onclick="openImageLightbox('${pid}', ${idx})" /></div>`).join("")}
         </div>
         <button class="carousel-btn prev" type="button" aria-label="Previous image" onclick="stepCarousel('${pid}', -1, ${images.length})">‹</button>
         <button class="carousel-btn next" type="button" aria-label="Next image" onclick="stepCarousel('${pid}', 1, ${images.length})">›</button>
         <div class="carousel-dots" id="dots-${pid}">
           ${images.map((_, idx) => `<button type="button" class="carousel-dot ${idx === activeSlide ? "active" : ""}" aria-label="Slide ${idx + 1}" onclick="setCarousel('${pid}', ${idx}, ${images.length})"></button>`).join("")}
         </div>`
      : `<img src="${safeMediaUrl(photoSrc)}" alt="${title}" onclick="openImageLightbox('${pid}', 0)" />`;

    const sahayakPill = p.assisted_by_gaon_sahayak
      ? `<span class="badge badge-indigo">🤝 ${escapeHtml(t("sahayakAssistedBadge"))}${p.sahayak_name ? `: ${escapeHtml(p.sahayak_name)}` : ""}</span>`
      : "";

    const qrBlock = p.qr_image_url
      ? `<div class="qr-passport-row">
           <img class="qr-thumb" src="${safeMediaUrl(p.qr_image_url)}" alt="QR Passport ${pid}" onclick="verifyQrPassport('${pid}')" />
           <div style="flex:1;min-width:0;">
             <div style="font-size:0.74rem;font-weight:800;color:var(--indigo);margin-bottom:4px;">${escapeHtml(t("qrPassportLabel"))}</div>
             <div class="badge badge-sha" style="margin-bottom:6px;word-break:break-all;">🔒 ${escapeHtml(p.security_signature || "SHA256-VERIFIED")}</div>
             <div>
               <button class="btn btn-outline" style="padding:5px 10px;font-size:0.76rem;" onclick="verifyQrPassport('${pid}')">${escapeHtml(t("verifyQrBtn"))}</button>
             </div>
           </div>
         </div>`
      : "";

    return `
      <article class="product-card">
        <div>
          <div class="product-media">
            ${mediaInner}
            <div class="product-media-overlay">
              <span class="badge badge-green">✓ ${escapeHtml(p.ai_confidence_pct || 98.7)}% ${escapeHtml(t("aiVerifiedBadge"))}</span>
              <span class="badge badge-amber">${pid}</span>
            </div>
            ${p.village ? `<span class="product-location-pill">📍 ${escapeHtml(p.village)}</span>` : ""}
          </div>

          <div style="margin-top:12px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;">
            <span class="badge badge-indigo">${escapeHtml(t("giBadgePrefix"))}: ${escapeHtml(p.gi_reference || p.craft_type)}</span>
            ${sahayakPill}
          </div>

          <h3 style="margin:10px 0 4px;font-size:1.06rem;color:var(--indigo);">${title}</h3>

          <div class="artisan-row">
            <div class="artisan-avatar">${escapeHtml(initialsOf(p.artisan_name))}</div>
            <div style="font-size:0.84rem;color:var(--muted);">
              <strong>${escapeHtml(t("artisanLabel"))}:</strong> ${escapeHtml(p.artisan_name)}
            </div>
          </div>

          <p style="margin:0 0 8px;font-size:0.84rem;color:var(--ink);">${escapeHtml(p.cultural_heritage_story || p.english_description)}</p>
          <div style="font-size:0.79rem;color:var(--muted);font-style:italic;margin-bottom:10px;">“${escapeHtml(p.original_boli || "")}”</div>

          <div class="tag-row" style="margin-bottom:10px;">
            ${(p.seo_tags || []).map((tag) => `<span class="seo-tag">#${escapeHtml(tag)}</span>`).join("")}
          </div>
        </div>

        <div style="display:grid;gap:10px;">
          <div class="price-box">
            <div class="price-grid-3">
              <div class="price-col">
                <small>${t("middlemanPriceLabel")}</small>
                <strong style="text-decoration:line-through;color:var(--muted);">₹${trader}</strong>
              </div>
              <div class="price-col highlight">
                <small>${t("fairPriceLabel")}</small>
                <strong>₹${direct}</strong>
              </div>
              <div class="price-col">
                <small>${t("onlineBenchmarkLabel")}</small>
                <strong>₹${online}</strong>
              </div>
            </div>
            <div class="price-meter" title="Trader Payout vs Fair Direct Price vs Online Retail">
              <div class="price-meter-trader" style="width:${traderPct}%;"></div>
              <div class="price-meter-fair" style="width:${fairExtraPct}%;"></div>
            </div>
          </div>

          <div style="display:flex;justify-content:space-between;font-size:0.78rem;font-weight:700;">
            <span style="color:var(--forest);">📈 +${uplift}% ${t("extraProfitLabel")}</span>
            <span style="color:var(--terracotta);">🏷️ ${buyerSaves}% ${t("buyerSavesLabel")}</span>
          </div>

          ${qrBlock}

          <button class="btn btn-primary" style="width:100%;" onclick="openCheckout('${p.product_id}')">
            🛡️ ${t("buyDirectBtn")} — ₹${direct}
          </button>
        </div>
      </article>
    `;
  }).join("");
}

window.setCarousel = function (productId, index, total) {
  state.carouselIndex[productId] = ((index % total) + total) % total;
  const track = document.getElementById(`track-${productId}`);
  const dots = document.getElementById(`dots-${productId}`);
  if (track) track.style.transform = `translateX(-${state.carouselIndex[productId] * 100}%)`;
  if (dots) {
    Array.from(dots.children).forEach((dot, i) => {
      dot.classList.toggle("active", i === state.carouselIndex[productId]);
    });
  }
};

window.stepCarousel = function (productId, delta, total) {
  const cur = state.carouselIndex[productId] || 0;
  window.setCarousel(productId, cur + delta, total);
};

// ==================== IMAGE LIGHTBOX & ZOOM VIEWER ====================
window.openImageLightbox = function (productId, startIndex = 0) {
  const product = state.productsLive.find((p) => p.product_id === productId)
    || state.artisanListings.find((p) => p.product_id === productId);
  if (!product) return;

  const fallback = product.product_image_url || CRAFT_DEFAULT_PHOTO[product.craft_type] || "/media/live_captured_product.jpg";
  const images = Array.isArray(product.product_images) && product.product_images.length > 0
    ? product.product_images
    : [fallback];

  state.lightbox = {
    images,
    index: Math.max(0, Math.min(startIndex, images.length - 1)),
    product,
    zoomed: false
  };

  renderLightbox();
  openModal("imageLightboxBackdrop");
};

window.openCustomImageLightbox = function (src, title) {
  state.lightbox = {
    images: [src],
    index: 0,
    product: { english_title: title || "Product Preview", artisan_name: state.session.artisan_name, village: state.session.village },
    zoomed: false
  };
  renderLightbox();
  openModal("imageLightboxBackdrop");
};

window.stepLightbox = function (delta) {
  const { images, index } = state.lightbox;
  if (!images.length) return;
  state.lightbox.index = ((index + delta) % images.length + images.length) % images.length;
  state.lightbox.zoomed = false;
  renderLightbox();
};

window.setLightboxSlide = function (idx) {
  state.lightbox.index = idx;
  state.lightbox.zoomed = false;
  renderLightbox();
};

window.toggleLightboxZoom = function () {
  state.lightbox.zoomed = !state.lightbox.zoomed;
  const stage = document.getElementById("lightboxStage");
  const btn = document.getElementById("lightboxZoomBtn");
  stage.classList.toggle("zoomed", state.lightbox.zoomed);
  if (btn) btn.textContent = state.lightbox.zoomed ? "🔎 1x" : "🔍 Zoom";
};

function renderLightbox() {
  const { images, index, product, zoomed } = state.lightbox;
  const img = document.getElementById("lightboxImg");
  const stage = document.getElementById("lightboxStage");
  const prevBtn = document.getElementById("lightboxPrev");
  const nextBtn = document.getElementById("lightboxNext");
  const counter = document.getElementById("lightboxCounter");
  const thumbs = document.getElementById("lightboxThumbs");
  const footer = document.getElementById("lightboxFooter");

  img.src = images[index];
  stage.classList.toggle("zoomed", zoomed);
  document.getElementById("lightboxZoomBtn").textContent = zoomed ? "🔎 1x" : "🔍 Zoom";
  document.getElementById("lightboxTitle").textContent = product?.english_title || "";
  document.getElementById("lightboxMeta").textContent = [
    product?.artisan_name ? `${t("artisanLabel")}: ${product.artisan_name}` : "",
    product?.village ? `📍 ${product.village}` : "",
    product?.gi_reference || ""
  ].filter(Boolean).join(" • ");

  const multi = images.length > 1;
  prevBtn.style.display = multi ? "grid" : "none";
  nextBtn.style.display = multi ? "grid" : "none";
  counter.textContent = `${index + 1} / ${images.length}`;

  thumbs.innerHTML = multi
    ? images.map((src, i) => `<img src="${src}" class="lightbox-thumb ${i === index ? "active" : ""}" onclick="setLightboxSlide(${i})" alt="Thumb ${i + 1}" />`).join("")
    : "";

  if (product?.product_id && product?.pricing?.recommended_direct_price) {
    footer.innerHTML = `
      <div style="font-size:0.88rem;">
        <strong>${t("fairPriceLabel")}:</strong>
        <span style="color:var(--forest);font-weight:800;font-size:1.08rem;">₹${product.pricing.recommended_direct_price}</span>
        ${product.security_signature ? `<span class="badge badge-sha" style="margin-left:8px;">${product.security_signature}</span>` : ""}
      </div>
      <button class="btn btn-primary" type="button" onclick="closeModal('imageLightboxBackdrop'); openCheckout('${product.product_id}')">
        🛡️ ${t("buyDirectBtn")} — ₹${product.pricing.recommended_direct_price}
      </button>
    `;
  } else {
    footer.innerHTML = "";
  }
}

document.addEventListener("keydown", (e) => {
  const modal = document.getElementById("imageLightboxBackdrop");
  if (!modal || !modal.classList.contains("open")) return;
  if (e.key === "Escape") closeModal("imageLightboxBackdrop");
  if (e.key === "ArrowLeft") window.stepLightbox(-1);
  if (e.key === "ArrowRight") window.stepLightbox(1);
});

// ==================== QR PASSPORT MODAL ====================
window.verifyQrPassport = async function (productId) {
  try {
    const res = await fetch("/api/verify-qr", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: productId })
    });
    const data = await res.json();
    if (!res.ok || !data.verified) {
      showToast(data.error || "QR verification failed");
      return;
    }

    document.getElementById("qrModalBody").innerHTML = `
      <div style="text-align:center;margin-bottom:14px;">
        <img src="${data.qr_image_url}" alt="QR Passport" style="width:190px;height:190px;border:1px solid var(--border);border-radius:12px;padding:8px;background:#fff;" />
        <div style="margin-top:8px;">
          <span class="badge badge-green">✓ ${t("qrVerifiedText")}</span>
        </div>
      </div>
      <div style="display:grid;gap:8px;background:var(--surface-alt);padding:14px;border-radius:12px;font-size:0.88rem;">
        <div><strong>Product ID:</strong> ${data.product_id}</div>
        <div><strong>${t("securitySigLabel")}:</strong> <span class="badge badge-sha">${data.security_signature}</span></div>
        <div><strong>${t("artisanLabel")}:</strong> ${data.verified_artisan}</div>
        <div><strong>${t("detectedCraftLabel")}:</strong> ${data.craft_type}</div>
        <div><strong>GI Reference:</strong> ${data.gi_reference}</div>
        <div><strong>${t("fairPriceLabel")}:</strong> ₹${data.fair_price_inr}</div>
        <div><strong>Rule:</strong> <span style="color:var(--danger);font-weight:700;">${t("antiFraudBanner")}</span></div>
      </div>
    `;
    openModal("qrModalBackdrop");
  } catch (err) {
    showToast("Error verifying QR passport");
  }
};

// ==================== ANTI-FRAUD PREPAID UPI CHECKOUT ====================
window.openCheckout = function (productId) {
  const product = state.productsLive.find((p) => p.product_id === productId);
  if (!product) return;
  state.checkoutProduct = product;
  const price = product.pricing.recommended_direct_price;
  const platformFee = (price * 0.05).toFixed(2);
  const gatewayFee = (price * 0.02).toFixed(2);
  const artisanNet = (price - price * 0.07).toFixed(2);

  document.getElementById("checkoutModalBody").innerHTML = `
    <div class="anti-fraud-banner">
      <span>🛡️</span>
      <span>${t("antiFraudBanner")}</span>
    </div>

    <div style="margin-bottom:14px;padding:12px;background:var(--surface-alt);border-radius:12px;">
      <div style="font-weight:800;color:var(--indigo);">${product.english_title}</div>
      <div style="font-size:0.82rem;color:var(--muted);margin-top:2px;">
        ${product.product_id} • <span class="badge badge-sha">${product.security_signature || ""}</span>
      </div>
      <div style="margin-top:8px;display:flex;justify-content:space-between;font-size:0.9rem;">
        <span>${t("fairPriceLabel")}:</span>
        <strong style="color:var(--forest);font-size:1.1rem;">₹${price}</strong>
      </div>
      <div style="font-size:0.76rem;color:var(--muted);margin-top:4px;">
        ${t("artisanLabel")} Direct Payout: ₹${artisanNet} (LokSetu 5%: ₹${platformFee} + UPI 2%: ₹${gatewayFee})
      </div>
    </div>

    <div class="cod-blocked-card">
      <label style="display:flex;align-items:center;gap:8px;cursor:not-allowed;font-weight:700;color:var(--muted);">
        <input type="radio" name="payMethod" value="COD" disabled />
        <span>🚫 ${t("codLabel")}</span>
        <span class="badge badge-danger" style="margin-left:auto;">BLOCKED</span>
      </label>
      <div style="font-size:0.76rem;color:var(--danger);margin-top:4px;">${t("codBlockedReason")}</div>
    </div>

    <div class="upi-active-card">
      <label style="display:flex;align-items:center;gap:8px;font-weight:800;color:var(--forest);">
        <input type="radio" name="payMethod" value="PREPAID_UPI" checked />
        <span>✅ ${t("upiPayLabel")}</span>
      </label>
    </div>

    <div class="form-grid">
      <div class="field">
        <label>${t("buyerNameLabel")}</label>
        <input id="chkBuyerName" type="text" value="Aarav Deshmukh" />
      </div>
      <div class="field">
        <label>${t("buyerUpiLabel")}</label>
        <input id="chkBuyerUpi" type="text" value="aarav@okaxis" />
      </div>
      <div class="field">
        <label>${t("pickupAddressLabel")}</label>
        <input id="chkAddress" type="text" value="Dharampeth, Nagpur — Doorstep Pickup / Collection" />
      </div>
      <div class="field">
        <label>${t("pickupSlotLabel")}</label>
        <select id="chkSlot">
          <option>Tomorrow 10:00 AM – 1:00 PM</option>
          <option>Tomorrow 3:00 PM – 6:00 PM</option>
        </select>
      </div>
      <button class="btn btn-green" type="button" onclick="confirmPrepaidCheckout()">
        ${t("confirmPayBtn")} (₹${price})
      </button>
    </div>
  `;
  openModal("checkoutModalBackdrop");
};

window.confirmPrepaidCheckout = async function () {
  if (!state.checkoutProduct) return;
  const payload = {
    product_id: state.checkoutProduct.product_id,
    payment_method: "PREPAID_UPI",
    buyer_name: document.getElementById("chkBuyerName").value,
    buyer_upi: document.getElementById("chkBuyerUpi").value,
    pickup_address: document.getElementById("chkAddress").value,
    pickup_slot: document.getElementById("chkSlot").value
  };

  const res = await fetch("/api/checkout", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const receipt = await res.json();
  if (!res.ok || !receipt.approved) {
    showToast(receipt.message || "Checkout blocked");
    return;
  }

  document.getElementById("checkoutModalBody").innerHTML = `
    <div style="text-align:center;padding:10px 0 14px;">
      <div style="font-size:2.4rem;">✅</div>
      <h3 style="margin:6px 0;color:var(--forest);">${t("orderSuccessTitle")}</h3>
      <p style="margin:0;color:var(--muted);font-size:0.88rem;">${t("orderReceiptNote")}</p>
    </div>
    <div style="display:grid;gap:8px;background:var(--surface-alt);padding:14px;border-radius:12px;font-size:0.86rem;">
      <div><strong>Order ID:</strong> ${receipt.order_id}</div>
      <div><strong>Product:</strong> ${receipt.product_title}</div>
      <div><strong>Payment Mode:</strong> <span class="badge badge-green">${receipt.delivery_and_payment}</span></div>
      <div><strong>Paid via UPI:</strong> ₹${receipt.total_paid_inr} (${receipt.buyer_upi})</div>
      <div><strong>Artisan Direct Payout:</strong> <strong style="color:var(--forest);">₹${receipt.artisan_direct_payout_inr}</strong> (${receipt.artisan_name})</div>
      <div><strong>Pickup Slot:</strong> ${receipt.pickup_slot}</div>
      <div><strong>Passport Signature:</strong> <span class="badge badge-sha">${receipt.security_signature}</span></div>
    </div>
  `;
};

// ==================== ARTISAN PORTAL (OTP + GAON SAHAYAK) ====================
function setPortalMode(mode) {
  state.portalMode = mode;
  document.getElementById("modeSelfBtn").classList.toggle("active", mode === "self");
  document.getElementById("modeSahayakBtn").classList.toggle("active", mode === "sahayak");
  const sahayakFields = document.getElementById("sahayakFields");
  sahayakFields.style.display = mode === "sahayak" ? "grid" : "none";
}

function renderSessionBadge() {
  const badge = document.getElementById("studioSessionBadge");
  if (!badge) return;
  const s = state.session;
  const modeText = s.assisted_by_gaon_sahayak
    ? `🤝 Gaon Sahayak: ${s.sahayak_name || "Helper"} → ${s.artisan_name}`
    : `👤 ${s.artisan_name} (${s.verified ? "OTP Verified" : "Demo Ready"})`;
  badge.textContent = modeText;
}

async function sendOtp() {
  const phone = document.getElementById("artisanPhoneInput").value.trim();
  const res = await fetch("/api/otp/send", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ phone, mode: state.portalMode })
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || "Invalid phone");
    return;
  }
  document.getElementById("otpVerifyBox").style.display = "block";
  document.getElementById("demoOtpBanner").textContent = `${t("demoOtpPrefix")} ${data.demo_otp}`;
  document.getElementById("otpInput").value = data.demo_otp;
  showToast(data.message);
}

async function verifyOtp() {
  const payload = {
    phone: document.getElementById("artisanPhoneInput").value.trim(),
    otp: document.getElementById("otpInput").value.trim(),
    artisan_name: document.getElementById("artisanNameInput").value.trim(),
    upi_id: document.getElementById("artisanUpiInput").value.trim(),
    mode: state.portalMode,
    sahayak_name: document.getElementById("sahayakNameInput").value.trim(),
    village: document.getElementById("villageInput").value.trim()
  };
  const res = await fetch("/api/otp/verify", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  if (!res.ok || !data.verified) {
    showToast(data.error || "OTP verification failed");
    return;
  }

  state.session = { verified: true, ...data.session };
  document.getElementById("portalLoginFormWrap").style.display = "none";
  document.getElementById("portalLoggedInWrap").style.display = "block";
  document.getElementById("sessionSummaryCard").innerHTML = `
    <div><strong>${escapeHtml(t("artisanLabel"))}:</strong> ${escapeHtml(state.session.artisan_name)}</div>
    <div><strong>UPI ID:</strong> ${escapeHtml(state.session.upi_id)}</div>
    <div><strong>Phone:</strong> +91-${escapeHtml(state.session.phone)}</div>
    <div><strong>Mode:</strong> ${
      state.session.assisted_by_gaon_sahayak
        ? `🤝 ${escapeHtml(t("modeSahayakTitle"))} (${escapeHtml(state.session.sahayak_name)})`
        : `✅ ${escapeHtml(t("modeSelfTitle"))}`
    }</div>
    <div><strong>Cluster:</strong> ${escapeHtml(state.session.village)}</div>
  `;
  renderSessionBadge();
  loadArtisanDashboard();
  showToast(t("sessionActiveTitle"));
}

function logoutPortal() {
  state.session.verified = false;
  document.getElementById("portalLoginFormWrap").style.display = "block";
  document.getElementById("portalLoggedInWrap").style.display = "none";
  renderSessionBadge();
}

async function loadArtisanDashboard() {
  try {
    const res = await fetch("/api/products?scope=artisan");
    const data = await res.json();
    state.artisanListings = data.products || [];
    renderArtisanDashboard();
  } catch (err) {
    console.error(err);
  }
}

function renderArtisanDashboard() {
  const box = document.getElementById("artisanListingsContainer");
  if (!box) return;
  if (!state.artisanListings.length) {
    box.innerHTML = `<div style="color:var(--muted);">No listings yet.</div>`;
    return;
  }

  box.innerHTML = state.artisanListings.map((p) => {
    const pid = escapeHtml(p.product_id);
    const isLive = p.status === "PUBLISHED_LIVE";
    const statusBadge = isLive
      ? `<span class="badge badge-green">${escapeHtml(t("statusPublished"))}</span>`
      : `<span class="badge badge-amber">${escapeHtml(t("statusDraft"))}</span>`;
    const photoSrc = p.product_image_url || CRAFT_DEFAULT_PHOTO[p.craft_type] || "/media/live_captured_product.jpg";
    return `
      <div style="display:flex;gap:12px;align-items:center;padding:12px;border:1px solid var(--border);border-radius:12px;background:#fcfaf6;">
        <img src="${safeMediaUrl(photoSrc)}" alt="${escapeHtml(p.craft_type)}" onclick="openImageLightbox('${pid}', 0)" style="width:62px;height:62px;object-fit:cover;border-radius:10px;flex-shrink:0;border:1px solid var(--border);cursor:zoom-in;" />
        <div style="flex:1;min-width:0;">
          <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
            <strong style="color:var(--indigo);font-size:0.9rem;">${escapeHtml(p.english_title)}</strong>
            ${statusBadge}
          </div>
          <div style="font-size:0.8rem;color:var(--muted);display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
            <span>ID: <strong>${pid}</strong></span>
            <span>${escapeHtml(t("fairPriceLabel"))}: <strong style="color:var(--forest);">₹${escapeHtml(p.pricing?.recommended_direct_price || 0)}</strong></span>
            <span>+${escapeHtml(p.pricing?.profit_uplift_pct || 0)}%</span>
            ${p.security_signature ? `<span class="badge badge-sha">${escapeHtml(p.security_signature)}</span>` : ""}
            <button type="button" class="btn btn-outline" style="margin-left:auto;padding:4px 10px;font-size:0.74rem;color:var(--danger);border-color:#fca5a5;" onclick="deleteArtisanProduct('${pid}')">🗑️ Delete</button>
          </div>
        </div>
      </div>
    `;
  }).join("");
}

window.deleteArtisanProduct = async function (productId) {
  const res = await fetch(`/api/products/${encodeURIComponent(productId)}`, { method: "DELETE" });
  const data = await res.json();
  if (!res.ok || !data.deleted) {
    showToast(data.error || "Failed to delete product");
    return;
  }
  showToast(`Deleted ${productId}`);
  loadMarketplaceProducts();
  loadArtisanDashboard();
};

// ==================== AI UPLOAD & LIVE DETECTION STUDIO ====================
async function openWebcam() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
    state.webcamStream = stream;
    const video = document.getElementById("webcamVideo");
    video.srcObject = stream;
    video.style.display = "block";
    document.getElementById("previewImage").style.display = "none";
    document.getElementById("btnCapturePhoto").style.display = "inline-flex";
    document.getElementById("btnCloseWebcam").style.display = "inline-flex";
  } catch (err) {
    showToast("Webcam unavailable in this browser — using photo upload / sample mode.");
  }
}

function closeWebcam() {
  if (state.webcamStream) {
    state.webcamStream.getTracks().forEach((track) => track.stop());
    state.webcamStream = null;
  }
  document.getElementById("webcamVideo").style.display = "none";
  document.getElementById("previewImage").style.display = "block";
  document.getElementById("btnCapturePhoto").style.display = "none";
  document.getElementById("btnCloseWebcam").style.display = "none";
}

function captureLivePhoto() {
  const video = document.getElementById("webcamVideo");
  const canvas = document.createElement("canvas");
  canvas.width = video.videoWidth || 640;
  canvas.height = video.videoHeight || 480;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
  const dataUrl = canvas.toDataURL("image/jpeg", 0.9);
  state.capturedImageData = dataUrl;
  state.uploadedFile = null;
  document.getElementById("previewImage").src = dataUrl;
  closeWebcam();
  runAiDetectionAndPricing();
}

function setMicUiState(listening, statusMsg) {
  state.isListening = listening;
  const btn = document.getElementById("btnMic");
  const label = document.getElementById("micBtnLabel");
  const status = document.getElementById("micStatusText");
  const levelWrap = document.getElementById("micLevelWrap");
  if (btn) btn.classList.toggle("listening", listening);
  if (label) label.textContent = listening ? t("micBtnListening") : t("micBtnStart");
  if (status && statusMsg !== undefined) status.textContent = statusMsg;
  if (levelWrap) levelWrap.style.display = listening ? "block" : "none";
}

function getTtsPlaybackRate() {
  const sel = document.getElementById("ttsSpeedSelect");
  const val = parseFloat(sel?.value || "1.25");
  return Number.isFinite(val) ? val : 1.25;
}

function stopSpeakingReply() {
  state.ttsSessionId += 1;
  if (state.ttsPauseTimer) {
    clearTimeout(state.ttsPauseTimer);
    state.ttsPauseTimer = null;
  }
  if (state.ttsAudio) {
    try {
      state.ttsAudio.pause();
      state.ttsAudio.currentTime = 0;
    } catch (_) {}
    state.ttsAudio = null;
  }
  if (state.ttsAudioUrl) {
    try { URL.revokeObjectURL(state.ttsAudioUrl); } catch (_) {}
    state.ttsAudioUrl = null;
  }
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  state.isSpeakingTts = false;
  const btn = document.getElementById("btnSpeakReply");
  if (btn) btn.textContent = t("listenReplyBtn");
}

function pickBestVoice(speechCode) {
  if (!("speechSynthesis" in window)) return null;
  const voices = window.speechSynthesis.getVoices() || [];
  if (!voices.length) return null;
  const target = (speechCode || "en-IN").toLowerCase();
  const prefix = target.split("-")[0];

  const matching = voices.filter((v) => {
    const vl = v.lang.toLowerCase();
    return vl === target || vl.startsWith(prefix + "-") || vl === prefix;
  });
  const pool = matching.length ? matching : voices.filter((v) => v.lang.toLowerCase().includes("in"));
  if (!pool.length) return null;

  // Prefer smoother natural/online voices over robotic legacy voices
  const preferredKeywords = ["natural", "online", "neural", "google", "neerja", "prabhat", "swara", "madhur", "heera", "lekha"];
  for (const kw of preferredKeywords) {
    const hit = pool.find((v) => v.name.toLowerCase().includes(kw));
    if (hit) return hit;
  }
  return pool.find((v) => v.lang.toLowerCase() === target) || pool[0];
}

function formatTextForSmoothSpeech(text, speechCode) {
  let out = (text || "").trim();
  const isEnglish = (speechCode || "").toLowerCase().startsWith("en");

  // Add natural breathing pauses around dashes, pipes, and parentheses
  out = out.replace(/\s*[—–|]+\s*/g, ", ");
  out = out.replace(/[()]/g, ", ");
  out = out.replace(/:\s*/g, ", ");

  if (isEnglish) {
    out = out.replace(/₹\s*([\d,]+(?:\.\d+)?)/g, "$1 rupees");
    out = out.replace(/\+(\d+(?:\.\d+)?)%/g, "plus $1 percent");
    out = out.replace(/\bSHA-256\b/gi, "S H A 256");
    out = out.replace(/\bUPI\b/g, "U P I");
    out = out.replace(/\bCOD\b/g, "C O D");
    out = out.replace(/\bGI\b/g, "G I");
  } else {
    out = out.replace(/₹\s*([\d,]+(?:\.\d+)?)/g, "₹ $1 ");
    out = out.replace(/\+(\d+(?:\.\d+)?)%/g, "$1% ");
  }

  return out.replace(/\s{2,}/g, " ").replace(/,\s*,+/g, ",").trim();
}

function splitIntoSpeechChunks(text) {
  const parts = text
    .split(/(?<=[.!?।])\s+/)
    .map((s) => s.trim())
    .filter(Boolean);
  return parts.length ? parts : [text];
}

async function speakSahayakReply(text, speechCode) {
  const clean = (text || "").trim();
  if (!clean) return;
  stopSpeakingReply();

  const sessionId = state.ttsSessionId;
  const langCode = speechCode || t("speechCode") || "en-IN";
  const rate = getTtsPlaybackRate();
  const btn = document.getElementById("btnSpeakReply");

  state.isSpeakingTts = true;
  if (btn) btn.textContent = t("stopReplyBtn");

  // 1. Primary: Natural neural voice via /api/tts played smoothly at Calm pace
  try {
    const res = await fetch("/api/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: clean, lang: langCode })
    });
    if (sessionId !== state.ttsSessionId) return;
    if (res.ok) {
      const blob = await res.blob();
      if (sessionId !== state.ttsSessionId) return;
      if (blob.size > 200) {
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        audio.playbackRate = rate;
        if ("preservesPitch" in audio) audio.preservesPitch = true;
        state.ttsAudio = audio;
        state.ttsAudioUrl = url;

        audio.onended = () => {
          if (sessionId === state.ttsSessionId) stopSpeakingReply();
        };
        audio.onerror = () => {
          if (sessionId === state.ttsSessionId) {
            speakViaBrowserSynthesis(clean, langCode, sessionId, rate);
          }
        };
        await audio.play();
        return;
      }
    }
  } catch (_) {
    if (sessionId !== state.ttsSessionId) return;
  }

  // 2. Fallback: Browser speechSynthesis if /api/tts is offline
  speakViaBrowserSynthesis(clean, langCode, sessionId, rate);
}

function speakViaBrowserSynthesis(clean, langCode, sessionId, rate) {
  const btn = document.getElementById("btnSpeakReply");
  if (!("speechSynthesis" in window)) {
    state.isSpeakingTts = false;
    if (btn) btn.textContent = t("listenReplyBtn");
    return;
  }

  const prepared = formatTextForSmoothSpeech(clean, langCode);
  const chunks = splitIntoSpeechChunks(prepared);

  const speakChunk = (idx) => {
    if (sessionId !== state.ttsSessionId || idx >= chunks.length) {
      if (sessionId === state.ttsSessionId) {
        state.isSpeakingTts = false;
        if (btn) btn.textContent = t("listenReplyBtn");
      }
      return;
    }

    const utter = new SpeechSynthesisUtterance(chunks[idx]);
    utter.lang = langCode;
    const voice = pickBestVoice(langCode);
    if (voice) utter.voice = voice;
    utter.rate = rate;
    utter.pitch = 1.0;
    utter.volume = 1.0;

    utter.onend = () => {
      if (sessionId !== state.ttsSessionId) return;
      state.ttsPauseTimer = setTimeout(() => speakChunk(idx + 1), 240);
    };
    utter.onerror = () => {
      if (sessionId !== state.ttsSessionId) return;
      state.isSpeakingTts = false;
      if (btn) btn.textContent = t("listenReplyBtn");
    };

    window.speechSynthesis.speak(utter);
  };

  state.ttsPauseTimer = setTimeout(() => speakChunk(0), 90);
}

function streamTextIntoElement(el, fullText) {
  if (!el) return;
  if (state.streamTimer) {
    clearInterval(state.streamTimer);
    state.streamTimer = null;
  }
  const clean = (fullText || "").trim();
  const words = clean.split(/\s+/).filter(Boolean);
  if (words.length <= 1) {
    el.textContent = clean;
    return;
  }
  let idx = 0;
  el.textContent = "";
  state.streamTimer = setInterval(() => {
    idx += 1;
    el.textContent = words.slice(0, idx).join(" ");
    if (idx >= words.length) {
      clearInterval(state.streamTimer);
      state.streamTimer = null;
    }
  }, 55);
}

function encodeWavPcm16(chunks, inputSampleRate, targetRate = 16000) {
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const merged = new Float32Array(totalLen);
  let offset = 0;
  for (const c of chunks) {
    merged.set(c, offset);
    offset += c.length;
  }

  let samples = merged;
  let outRate = inputSampleRate;
  if (inputSampleRate > targetRate) {
    const ratio = inputSampleRate / targetRate;
    const newLen = Math.max(1, Math.round(merged.length / ratio));
    samples = new Float32Array(newLen);
    for (let i = 0; i < newLen; i++) {
      samples[i] = merged[Math.min(merged.length - 1, Math.floor(i * ratio))];
    }
    outRate = targetRate;
  }

  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);
  const writeStr = (pos, s) => {
    for (let i = 0; i < s.length; i++) view.setUint8(pos + i, s.charCodeAt(i));
  };

  writeStr(0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  writeStr(8, "WAVE");
  writeStr(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, outRate, true);
  view.setUint32(28, outRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeStr(36, "data");
  view.setUint32(40, samples.length * 2, true);

  let idx = 44;
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(idx, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    idx += 2;
  }
  return new Blob([view], { type: "audio/wav" });
}

async function startWavFallbackRecording() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    setMicUiState(false, "Microphone unavailable in this browser — type below & press Enter.");
    showToast("Microphone unavailable — type your question below.");
    return;
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    const ctx = new AudioCtx();
    const source = ctx.createMediaStreamSource(stream);
    const processor = ctx.createScriptProcessor(4096, 1, 1);
    const chunks = [];
    let hadSpeech = false;
    let silenceStart = 0;
    const startedAt = Date.now();

    const recorder = {
      stream,
      ctx,
      source,
      processor,
      chunks,
      sampleRate: ctx.sampleRate,
      stopped: false
    };
    state.wavRecorder = recorder;
    setMicUiState(true, `🎙️ Recording (${t("speechCode")})... Speak now, pause or tap to send.`);

    processor.onaudioprocess = (ev) => {
      if (recorder.stopped) return;
      const input = ev.inputBuffer.getChannelData(0);
      chunks.push(new Float32Array(input));

      let sum = 0;
      for (let i = 0; i < input.length; i++) sum += input[i] * input[i];
      const rms = Math.sqrt(sum / input.length);
      const bar = document.getElementById("micLevelBar");
      if (bar) bar.style.width = `${Math.min(100, Math.max(8, Math.round(rms * 550)))}%`;

      const now = Date.now();
      if (rms > 0.018) {
        hadSpeech = true;
        silenceStart = 0;
      } else if (hadSpeech) {
        if (!silenceStart) silenceStart = now;
        if (now - silenceStart > 2000) {
          stopWavFallbackRecording(true);
        }
      } else if (now - startedAt > 9000) {
        stopWavFallbackRecording(true);
      }
    };

    source.connect(processor);
    processor.connect(ctx.destination);
  } catch (err) {
    setMicUiState(false, "Mic permission denied. Allow microphone access in browser settings or type below.");
    showToast("Please allow microphone permission in your browser.");
  }
}

async function stopWavFallbackRecording(shouldTranscribe) {
  const rec = state.wavRecorder;
  if (!rec || rec.stopped) return;
  rec.stopped = true;
  state.wavRecorder = null;

  try { rec.processor.disconnect(); } catch (_) {}
  try { rec.source.disconnect(); } catch (_) {}
  try { rec.stream.getTracks().forEach((tr) => tr.stop()); } catch (_) {}
  try { await rec.ctx.close(); } catch (_) {}

  if (!shouldTranscribe || !rec.chunks.length) {
    setMicUiState(false, t("micIdleHint"));
    return;
  }

  setMicUiState(false, "⏳ Converting your voice to text...");
  try {
    const wavBlob = encodeWavPcm16(rec.chunks, rec.sampleRate);
    const fd = new FormData();
    fd.append("audio", wavBlob, "speech.wav");
    fd.append("lang", t("speechCode"));

    const res = await fetch("/api/speech-to-text", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok || !data.success || !data.transcript) {
      setMicUiState(false, data.error || "Could not hear clearly. Try speaking closer or type below.");
      showToast(data.error || "Could not transcribe voice.");
      return;
    }

    document.getElementById("boliInput").value = data.transcript;
    await handleSpokenInput(data.transcript, { autoSpeak: true });
  } catch (err) {
    setMicUiState(false, "Voice transcription error. Please type your question below.");
    showToast("Voice transcription error.");
  }
}

function startWebSpeechRecognition() {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    startWavFallbackRecording();
    return;
  }

  const rec = new SpeechRec();
  rec.lang = t("speechCode");
  rec.interimResults = true;
  rec.continuous = false;
  rec.maxAlternatives = 1;

  state.speechRecognition = rec;
  state.liveInterimTranscript = "";
  state.speechFinalHandled = false;
  setMicUiState(true, `🎙️ Listening (${t("speechCode")})... Speak now!`);

  let levelTick = 0;
  const pulseInterval = setInterval(() => {
    if (!state.isListening || state.wavRecorder) {
      clearInterval(pulseInterval);
      return;
    }
    levelTick = (levelTick + 1) % 6;
    const bar = document.getElementById("micLevelBar");
    if (bar) bar.style.width = `${22 + ((levelTick * 13) % 60)}%`;
  }, 140);

  rec.onresult = (event) => {
    let finalPart = "";
    let interimPart = "";
    for (let i = 0; i < event.results.length; i++) {
      const res = event.results[i];
      const txt = res[0]?.transcript || "";
      if (res.isFinal) {
        finalPart += txt + " ";
      } else {
        interimPart += txt + " ";
      }
    }
    const combined = (finalPart + interimPart).trim();
    if (combined) {
      state.liveInterimTranscript = combined;
      document.getElementById("boliInput").value = combined;
      const bar = document.getElementById("micLevelBar");
      if (bar) bar.style.width = "88%";
      const status = document.getElementById("micStatusText");
      if (status) status.textContent = `🗣️ Hearing: "${combined}"`;
    }

    if (finalPart.trim() && !state.speechFinalHandled) {
      state.speechFinalHandled = true;
      clearInterval(pulseInterval);
      setMicUiState(false, "🤖 AI Sahayak is replying...");
      try { rec.stop(); } catch (_) {}
      handleSpokenInput(finalPart.trim(), { autoSpeak: true });
    }
  };

  rec.onerror = (event) => {
    clearInterval(pulseInterval);
    const errCode = event?.error || "unknown";
    if (errCode === "network" || errCode === "service-not-allowed" || errCode === "language-not-supported") {
      state.speechRecognition = null;
      state.isListening = false;
      startWavFallbackRecording();
      return;
    }
    if (errCode === "not-allowed" || errCode === "permission-denied") {
      setMicUiState(false, "Microphone permission blocked. Allow Mic in browser address bar.");
      showToast("Microphone permission blocked by browser.");
      return;
    }
    if (errCode === "no-speech") {
      if (state.liveInterimTranscript.trim() && !state.speechFinalHandled) {
        state.speechFinalHandled = true;
        handleSpokenInput(state.liveInterimTranscript.trim(), { autoSpeak: true });
        return;
      }
      setMicUiState(false, "No speech detected — tap Speak on Mic and speak clearly.");
      showToast("No speech detected. Try again!");
      return;
    }
    if (errCode !== "aborted") {
      setMicUiState(false, "Mic paused — tap Speak on Mic or type below.");
    }
  };

  rec.onend = () => {
    clearInterval(pulseInterval);
    state.speechRecognition = null;
    if (state.wavRecorder) return; // switched to WAV fallback
    const captured = state.liveInterimTranscript.trim();
    if (!state.speechFinalHandled && captured) {
      state.speechFinalHandled = true;
      setMicUiState(false, "🤖 AI Sahayak is replying...");
      handleSpokenInput(captured, { autoSpeak: true });
      return;
    }
    if (state.isListening) {
      setMicUiState(false, t("micIdleHint"));
    }
  };

  try {
    rec.start();
  } catch (err) {
    clearInterval(pulseInterval);
    state.speechRecognition = null;
    startWavFallbackRecording();
  }
}

function toggleVoiceMic() {
  if (state.isListening) {
    if (state.wavRecorder) {
      stopWavFallbackRecording(true);
      return;
    }
    if (state.speechRecognition) {
      try { state.speechRecognition.stop(); } catch (_) {}
      return;
    }
  }

  stopSpeakingReply();
  startWebSpeechRecognition();
}

async function handleSpokenInput(spokenText, { autoSpeak = false } = {}) {
  const clean = (spokenText || "").trim();
  state.lastSpokenInput = clean;
  if (clean) {
    document.getElementById("boliInput").value = clean;
  }

  try {
    if (!state.aiDetection) {
      await runAiDetectionAndPricing({ skipSahayak: true });
    }
    const status = document.getElementById("micStatusText");
    if (status) status.textContent = "🤖 AI Sahayak is replying...";

    await refreshAiSahayakOnly(clean, true, true);

    const s = state.aiSahayak || {};
    if (status) {
      status.textContent = clean
        ? `✅ Responded to: "${clean.slice(0, 64)}${clean.length > 64 ? "..." : ""}"`
        : t("micIdleHint");
    }

    if (autoSpeak && document.getElementById("autoSpeakToggle")?.checked && s.sahayak_answer_local) {
      speakSahayakReply(s.sahayak_answer_local, s.speech_code || t("speechCode"));
    }
  } catch (err) {
    console.error("AI Sahayak response error:", err);
    setMicUiState(false, "Could not reach AI Sahayak server. Check Flask is running.");
    showToast("Could not reach AI Sahayak server.");
  }
}

async function runAiDetectionAndPricing(opts = {}) {
  try {
    const hint = document.getElementById("craftPresetSelect").value;
    let res;

    if (state.uploadedFile) {
      const fd = new FormData();
      fd.append("image", state.uploadedFile);
      fd.append("craft_hint", hint);
      res = await fetch("/api/detect-craft", { method: "POST", body: fd });
    } else {
      res = await fetch("/api/detect-craft", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          image_data: state.capturedImageData || "",
          source_mode: state.capturedImageData ? "webcam" : "sample",
          craft_hint: hint
        })
      });
    }

    const detection = await res.json();
    state.aiDetection = detection;
    if (!state.uploadedFile && !state.capturedImageData && detection.image_url) {
      document.getElementById("previewImage").src = detection.image_url;
    }
    if (!opts.skipSahayak) {
      await refreshAiSahayakOnly(undefined, false);
    }
    renderAiResults();
  } catch (err) {
    console.error("Detection error:", err);
    showToast("Error running Vision AI detection.");
  }
}

async function refreshAiSahayakOnly(explicitText, allowCraftOverride = false, animateReply = false) {
  if (!state.aiDetection) return;
  const typed = (explicitText !== undefined ? explicitText : document.getElementById("boliInput").value).trim();
  const spoken = typed || t("sampleQ1");
  state.lastSpokenInput = typed;

  const res = await fetch("/api/ai-sahayak", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      spoken_text: spoken,
      craft_type: state.aiDetection.craft_type,
      lang: state.lang,
      allow_craft_override: allowCraftOverride
    })
  });
  const data = await res.json();
  state.aiSahayak = data;

  // If the speaker explicitly asked about a specific craft, update detection pricing/heritage to match
  if (data.detected_craft_override && data.pricing && data.heritage) {
    state.aiDetection.craft_type = data.detected_craft_override;
    state.aiDetection.pricing = data.pricing;
    state.aiDetection.heritage = data.heritage;
    if (!state.uploadedFile && !state.capturedImageData && CRAFT_DEFAULT_PHOTO[data.detected_craft_override]) {
      document.getElementById("previewImage").src = CRAFT_DEFAULT_PHOTO[data.detected_craft_override];
    }
  }
  renderAiResults({ animateReply });
}

function renderAiResults(opts = {}) {
  const d = state.aiDetection;
  if (!d) return;
  const p = d.pricing;
  const h = d.heritage;
  const s = state.aiSahayak || {};
  const explain = s.product_explain_local || {};

  document.getElementById("aiConfidenceBadge").textContent = `${d.ai_confidence_pct}% ${t("aiVerifiedBadge")}`;
  document.getElementById("resCraftName").textContent = d.craft_type;
  document.getElementById("resModelSource").textContent = `${d.model_source} • ${h.district}`;
  document.getElementById("resSahayakAnswer").textContent = s.sahayak_answer_local || "";
  document.getElementById("resEnglishDesc").textContent = s.english_description || h.story;

  // Sync Inline Smart AI Sahayak Reply card inside Section 2
  const inlineAnswer = document.getElementById("inlineSahayakAnswer");
  const inlineEnglish = document.getElementById("inlineEnglishDesc");
  const inlineSpokenRow = document.getElementById("inlineSpokenRow");
  const inlineSpokenText = document.getElementById("inlineSpokenText");
  const inlineCraftPill = document.getElementById("inlineSahayakCraftPill");
  if (inlineAnswer) {
    if (opts.animateReply) {
      streamTextIntoElement(inlineAnswer, s.sahayak_answer_local || "");
    } else {
      if (state.streamTimer) {
        clearInterval(state.streamTimer);
        state.streamTimer = null;
      }
      inlineAnswer.textContent = s.sahayak_answer_local || "";
    }
  }
  if (inlineEnglish) inlineEnglish.textContent = s.english_description || h.story;
  const whatEl = document.getElementById("inlineWhatItIs");
  const howEl = document.getElementById("inlineHowMade");
  const whyEl = document.getElementById("inlineWhySpecial");
  if (whatEl) whatEl.textContent = explain.what_it_is || h.what_it_is || h.story || "";
  if (howEl) howEl.textContent = explain.how_it_is_made || h.how_it_is_made || "";
  if (whyEl) whyEl.textContent = explain.why_special || h.why_special || "";

  if (inlineCraftPill) {
    inlineCraftPill.style.display = "inline-flex";
    inlineCraftPill.textContent = `${d.craft_type} • ₹${p.recommended_direct_price}`;
  }
  if (inlineSpokenRow && inlineSpokenText) {
    const shownSpoken = state.lastSpokenInput || document.getElementById("boliInput").value.trim();
    if (shownSpoken) {
      inlineSpokenRow.style.display = "block";
      inlineSpokenText.textContent = `"${shownSpoken}"`;
    } else {
      inlineSpokenRow.style.display = "none";
    }
  }

  document.getElementById("resTraderPrice").textContent = `₹${p.trader_payout}`;
  document.getElementById("resDirectPrice").textContent = `₹${p.recommended_direct_price}`;
  document.getElementById("resOnlinePrice").textContent = `₹${p.online_retail_benchmark}`;
  document.getElementById("resProfitBadge").textContent = `+${p.profit_uplift_pct}% ${t("extraProfitLabel")}`;
  document.getElementById("resNetPayout").textContent = `₹${p.net_artisan_payout}`;
  document.getElementById("resBuyerSaves").textContent = `${p.buyer_savings_pct}%`;

  document.getElementById("resGiRef").textContent = h.gi_info;
  document.getElementById("resStory").textContent = h.story;
  document.getElementById("resSeoTags").innerHTML = (h.seo_tags || [])
    .map((tag) => `<span class="seo-tag">#${tag}</span>`)
    .join("");
}

async function submitProductDecision(action) {
  if (!state.aiDetection) await runAiDetectionAndPricing();
  const d = state.aiDetection;
  const s = state.aiSahayak || {};
  const spoken = document.getElementById("boliInput").value.trim() || t("sampleQ2");

  const payload = {
    action,
    craft_type: d.craft_type,
    artisan_name: state.session.artisan_name,
    upi_id: state.session.upi_id,
    lang: state.lang,
    original_boli: spoken,
    english_description: s.english_description || d.heritage.story,
    ai_confidence_pct: d.ai_confidence_pct,
    product_image_url: d.image_url,
    assisted_by_gaon_sahayak: state.session.assisted_by_gaon_sahayak,
    sahayak_name: state.session.sahayak_name,
    village: state.session.village
  };

  const res = await fetch("/api/publish-product", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  const box = document.getElementById("publishOutcomeBox");
  box.style.display = "block";

  if (data.status === "PUBLISHED_LIVE") {
    box.style.background = "var(--forest-soft)";
    box.style.border = "2px solid var(--forest)";
    box.innerHTML = `
      <div style="font-weight:800;color:var(--forest);margin-bottom:8px;">✅ ${t("publishSuccessMsg")}</div>
      <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
        <img src="${data.record.qr_image_url}" alt="New QR" style="width:82px;height:82px;border-radius:8px;background:#fff;padding:4px;border:1px solid var(--border);" />
        <div style="font-size:0.84rem;">
          <div><strong>Product ID:</strong> ${data.record.product_id}</div>
          <div><span class="badge badge-sha">${data.record.security_signature}</span></div>
          <div style="margin-top:6px;">
            <button class="btn btn-indigo" style="padding:6px 12px;font-size:0.8rem;" onclick="switchTab('marketplace')">
              ${t("navMarketplace")} →
            </button>
          </div>
        </div>
      </div>
    `;
    showToast(t("publishSuccessMsg"));
  } else {
    box.style.background = "var(--amber-soft)";
    box.style.border = "2px solid var(--zari)";
    box.innerHTML = `
      <div style="font-weight:800;color:#92400e;margin-bottom:4px;">📝 ${t("draftSuccessMsg")}</div>
      <div style="font-size:0.84rem;color:var(--ink);">
        Status: <strong>${data.record.status}</strong> • ID: ${data.record.product_id}
      </div>
    `;
    showToast(t("draftSuccessMsg"));
  }

  loadMarketplaceProducts();
  loadArtisanDashboard();
}

// ==================== INITIALIZATION ====================
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => applyLanguage(btn.dataset.lang));
  });

  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.addEventListener("click", () => window.switchTab(btn.dataset.tab));
  });

  document.querySelectorAll("#craftFilterRow .chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll("#craftFilterRow .chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      state.craftFilter = chip.dataset.craft;
      renderMarketplace();
    });
  });

  document.getElementById("marketSearch").addEventListener("input", (e) => {
    state.searchQuery = e.target.value;
    renderMarketplace();
  });

  document.getElementById("modeSelfBtn").addEventListener("click", () => setPortalMode("self"));
  document.getElementById("modeSahayakBtn").addEventListener("click", () => setPortalMode("sahayak"));
  document.getElementById("btnSendOtp").addEventListener("click", sendOtp);
  document.getElementById("btnVerifyOtp").addEventListener("click", verifyOtp);
  document.getElementById("btnLogoutPortal").addEventListener("click", logoutPortal);
  document.getElementById("btnGoToAiStudio").addEventListener("click", () => window.switchTab("ai-studio"));

  document.getElementById("btnOpenWebcam").addEventListener("click", openWebcam);
  document.getElementById("btnCapturePhoto").addEventListener("click", captureLivePhoto);
  document.getElementById("btnCloseWebcam").addEventListener("click", closeWebcam);
  document.getElementById("btnUseSample").addEventListener("click", () => {
    state.capturedImageData = null;
    state.uploadedFile = null;
    document.getElementById("craftPresetSelect").value = "";
    document.getElementById("previewImage").src = "/media/live_captured_product.jpg";
    runAiDetectionAndPricing();
  });

  document.getElementById("fileUploadInput").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    state.uploadedFile = file;
    state.capturedImageData = null;
    const reader = new FileReader();
    reader.onload = (ev) => {
      document.getElementById("previewImage").src = ev.target.result;
      runAiDetectionAndPricing();
    };
    reader.readAsDataURL(file);
  });

  document.getElementById("craftPresetSelect").addEventListener("change", () => {
    state.capturedImageData = null;
    state.uploadedFile = null;
    runAiDetectionAndPricing();
  });

  document.getElementById("btnMic").addEventListener("click", toggleVoiceMic);
  document.getElementById("btnAskSahayak").addEventListener("click", () => {
    const text = document.getElementById("boliInput").value.trim() || t("sampleQ1");
    handleSpokenInput(text, { autoSpeak: true });
  });
  document.getElementById("btnSpeakReply").addEventListener("click", () => {
    if (state.isSpeakingTts) {
      stopSpeakingReply();
      return;
    }
    const text = state.aiSahayak?.sahayak_answer_local || document.getElementById("inlineSahayakAnswer")?.textContent;
    speakSahayakReply(text, state.aiSahayak?.speech_code || t("speechCode"));
  });
  document.getElementById("boliInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSpokenInput(e.target.value.trim(), { autoSpeak: true });
    }
  });
  document.getElementById("btnSampleQ1").addEventListener("click", () => {
    document.getElementById("boliInput").value = t("sampleQ1");
    handleSpokenInput(t("sampleQ1"), { autoSpeak: true });
  });
  document.getElementById("btnSampleQ2").addEventListener("click", () => {
    document.getElementById("boliInput").value = t("sampleQ2");
    handleSpokenInput(t("sampleQ2"), { autoSpeak: true });
  });
  document.getElementById("btnRunAi").addEventListener("click", runAiDetectionAndPricing);
  document.getElementById("btnPublishLive").addEventListener("click", () => submitProductDecision("PUBLISH_LIVE"));
  document.getElementById("btnSaveDraft").addEventListener("click", () => submitProductDecision("SAVE_DRAFT"));

  if ("speechSynthesis" in window) {
    window.speechSynthesis.getVoices();
    window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
  }

  applyLanguage("en");
  loadMarketplaceProducts();
  loadArtisanDashboard();
  runAiDetectionAndPricing();
});
