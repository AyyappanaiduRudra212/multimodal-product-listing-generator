import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  PackagePlus,
  Layers3,
  ClipboardCheck,
  Wallet,
  Sparkles,
  Upload,
  Image as ImageIcon,
  CheckCircle2,
  ShieldCheck,
  Cpu,
  Menu,
  X,
  ArrowUpRight,
  FileText,
  ChevronRight,
  Activity,
  Clock3,
  AlertCircle,
  Download,
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/api/v1/products";

const pipeline = [
  "Product image analysis",
  "Brand voice content generation",
  "Catalogue attribute extraction",
  "Restricted claim validation",
  "Cost and token tracking",
  "Human review assignment",
];

const navigation = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "upload", label: "Product Upload", icon: PackagePlus },
  { id: "batch", label: "Batch Processing", icon: Layers3 },
  { id: "reviews", label: "Human Review", icon: ClipboardCheck },
  { id: "costs", label: "Cost Tracking", icon: Wallet },
];

function App() {
  const [activeTab, setActiveTab] = useState("upload");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [form, setForm] = useState({
    sku: "",
    specification_1: "",
    specification_2: "",
    specification_3: "",
    brand_voice: "Professional",
  });
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const createBatchRow = () => ({
    sku: "",
    specification_1: "",
    specification_2: "",
    specification_3: "",
    brand_voice: "Professional",
    image: null,
  });

  const [batchItems, setBatchItems] = useState([createBatchRow()]);
  const [batchLoading, setBatchLoading] = useState(false);
  const [batchError, setBatchError] = useState("");
  const [batchResult, setBatchResult] = useState(null);

  const [reviews, setReviews] = useState([]);
  const [reviewLoading, setReviewLoading] = useState(false);
  const [reviewError, setReviewError] = useState("");
  const [reviewFilter, setReviewFilter] = useState("pending");
  const [selectedReview, setSelectedReview] = useState(null);
  const [reviewComment, setReviewComment] = useState("");
  const [reviewSaving, setReviewSaving] = useState(false);
  const [reviewNotice, setReviewNotice] = useState("");
  const [costSummary, setCostSummary] = useState(null);
  const [costLoading, setCostLoading] = useState(false);
  const [costError, setCostError] = useState("");
  const [overviewPending, setOverviewPending] = useState([]);
  const [overviewLoading, setOverviewLoading] = useState(false);
  const [overviewError, setOverviewError] = useState("");

  function handleChange(event) {
    setForm((previous) => ({
      ...previous,
      [event.target.name]: event.target.value,
    }));
  }

  function handleImageChange(event) {
    const file = event.target.files?.[0] || null;
    setImage(file);
    setPreview(file ? URL.createObjectURL(file) : "");
    setError("");
  }

  async function handleUpload(event) {
    event.preventDefault();
    const uploadForm = event.currentTarget;
    if (!image) {
      setError("Please select a product image before generating the listing.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    Object.entries(form).forEach(([key, value]) => formData.append(key, value));
    formData.append("image", image);

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: "POST",
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Product upload failed.");
      }
      setResult(data);
      uploadForm.reset();
      setForm({
        sku: "",
        specification_1: "",
        specification_2: "",
        specification_3: "",
        brand_voice: "Professional",
      });
      setImage(null);
      setPreview("");
    } catch (err) {
      setError(`${err.message} Please check that the backend is running.`);
    } finally {
      setLoading(false);
    }
  }

  function updateBatchItem(index, field, value) {
    setBatchItems((previous) =>
      previous.map((item, itemIndex) =>
        itemIndex === index ? { ...item, [field]: value } : item
      )
    );
  }

  function addBatchItem() {
    if (batchItems.length >= 50) {
      setBatchError("A batch can contain a maximum of 50 products.");
      return;
    }
    setBatchError("");
    setBatchItems((previous) => [...previous, createBatchRow()]);
  }

  function removeBatchItem(index) {
    setBatchItems((previous) =>
      previous.filter((_, itemIndex) => itemIndex !== index)
    );
  }

  async function handleBatchUpload(event) {
    event.preventDefault();
    const batchForm = event.currentTarget;
    setBatchError("");
    setBatchResult(null);

    if (batchItems.length < 1 || batchItems.length > 50) {
      setBatchError("Please add between 1 and 50 products.");
      return;
    }

    const missingIndex = batchItems.findIndex(
      (item) =>
        !item.sku.trim() ||
        !item.specification_1.trim() ||
        !item.specification_2.trim() ||
        !item.specification_3.trim() ||
        !item.image
    );

    if (missingIndex !== -1) {
      setBatchError(
        `Complete all fields and select an image for product ${missingIndex + 1}.`
      );
      return;
    }

    const normalizedSkus = batchItems.map((item) => item.sku.trim().toLowerCase());
    if (new Set(normalizedSkus).size !== normalizedSkus.length) {
      setBatchError("Each product must have a unique SKU.");
      return;
    }

    const products = batchItems.map((item) => ({
      sku: item.sku.trim(),
      specification_1: item.specification_1.trim(),
      specification_2: item.specification_2.trim(),
      specification_3: item.specification_3.trim(),
      brand_voice: item.brand_voice,
    }));

    const formData = new FormData();
    formData.append("products", JSON.stringify(products));
    batchItems.forEach((item) => formData.append("images", item.image));

    setBatchLoading(true);
    try {
      const response = await fetch(`${API_URL}/batch-upload`, {
        method: "POST",
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Batch processing failed.");
      }
      setBatchResult(data);

      // Clear the submitted inputs while keeping the batch results visible.
      batchForm.reset();
      setBatchItems([createBatchRow()]);
    } catch (err) {
      setBatchError(`${err.message} Please check that the backend is running.`);
    } finally {
      setBatchLoading(false);
    }
  }

  async function loadReviews(filter = reviewFilter) {
    setReviewLoading(true);
    setReviewError("");
    setReviewNotice("");
    try {
      const endpoint = filter === "pending" ? "/reviews/pending" : "/reviews";
      const response = await fetch(`${API_URL}${endpoint}`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Unable to load review records.");
      const records = Array.isArray(data) ? data :
        Array.isArray(data.reviews) ? data.reviews :
        Array.isArray(data.items) ? data.items : [];
      setReviews(records);
      const currentRecord = selectedReview
        ? records.find((item) => item.sku === selectedReview.sku)
        : null;

      if (currentRecord) {
        setSelectedReview(currentRecord);
        setReviewComment(currentRecord.reviewer_comment || "");
      } else if (records.length > 0) {
        setSelectedReview(records[0]);
        setReviewComment(records[0].reviewer_comment || "");
      } else {
        setSelectedReview(null);
        setReviewComment("");
      }
    } catch (err) {
      setReviewError(`${err.message} Please check that the backend is running.`);
    } finally {
      setReviewLoading(false);
    }
  }

  async function openReview(sku) {
    setReviewError("");
    setReviewNotice("");
    try {
      const response = await fetch(`${API_URL}/reviews/${encodeURIComponent(sku)}`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Unable to load this review.");
      setSelectedReview(data);
      setReviewComment(data.reviewer_comment || "");
    } catch (err) {
      setReviewError(err.message);
    }
  }

  async function submitReviewDecision(decision) {
    if (!selectedReview?.sku) return;
    setReviewSaving(true);
    setReviewError("");
    setReviewNotice("");
    try {
      const formData = new FormData();
      formData.append("decision", decision);
      formData.append("reviewer_comment", reviewComment);
      const response = await fetch(`${API_URL}/reviews/${encodeURIComponent(selectedReview.sku)}`, {
        method: "PUT", body: formData
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Unable to save the review decision.");
      setSelectedReview(data);
      setReviewNotice(`SKU ${selectedReview.sku} was ${decision}.`);
      await loadReviews(reviewFilter);
    } catch (err) {
      setReviewError(err.message);
    } finally {
      setReviewSaving(false);
    }
  }

  function selectTab(id) {
    setActiveTab(id);
    setMobileMenu(false);
  }

  function downloadResult() {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${result.sku || "product"}-listing.json`;
    link.click();
    URL.revokeObjectURL(url);
  }

  const pageTitle =
    navigation.find((item) => item.id === activeTab)?.label || "Workspace";

  useEffect(() => {
    if (activeTab === "reviews") loadReviews(reviewFilter);
  }, [activeTab, reviewFilter]);

  async function loadCostSummary() {
    setCostLoading(true);
    setCostError("");
    try {
      const response = await fetch(`${API_URL}/cost-summary`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Unable to load cost summary.");
      setCostSummary(data);
    } catch (err) {
      setCostError(`${err.message} Please check that the backend is running.`);
    } finally {
      setCostLoading(false);
    }
  }

  useEffect(() => {
    if (activeTab === "costs") loadCostSummary();
  }, [activeTab]);

  async function loadOverview() {
    setOverviewLoading(true);
    setOverviewError("");
    try {
      const [costResponse, reviewResponse] = await Promise.all([
        fetch(`${API_URL}/cost-summary`),
        fetch(`${API_URL}/reviews/pending`),
      ]);
      const [costData, reviewData] = await Promise.all([
        costResponse.json(),
        reviewResponse.json(),
      ]);
      if (!costResponse.ok) {
        throw new Error(costData.detail || "Unable to load usage summary.");
      }
      if (!reviewResponse.ok) {
        throw new Error(reviewData.detail || "Unable to load pending reviews.");
      }
      setCostSummary(costData);
      const pendingRecords = Array.isArray(reviewData)
        ? reviewData
        : Array.isArray(reviewData.reviews)
          ? reviewData.reviews
          : Array.isArray(reviewData.items)
            ? reviewData.items
            : [];
      setOverviewPending(pendingRecords);
    } catch (err) {
      setOverviewError(`${err.message} Please check that the backend is running.`);
    } finally {
      setOverviewLoading(false);
    }
  }

  useEffect(() => {
    if (activeTab === "overview") loadOverview();
  }, [activeTab]);

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-mark">R</div>
          <div className="brand-copy">
            <strong>MULTIMODAL</strong>
            <span>INTELLIGENT SOLUTIONS</span>
          </div>
          <button
            className="mobile-close"
            onClick={() => setMobileMenu(false)}
            aria-label="Close menu"
          >
            <X size={19} />
          </button>
        </div>

        <div className="workspace-label">WORKSPACE</div>
        <nav className="navigation" aria-label="Main navigation">
          {navigation.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`nav-link ${activeTab === id ? "nav-active" : ""}`}
              onClick={() => selectTab(id)}
            >
              <Icon size={18} strokeWidth={1.8} />
              <span>{label}</span>
              {activeTab === id && <span className="nav-indicator" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-status">
            <span className="online-dot" />
            <div>
              <strong>AI services</strong>
              <span>Integration configured</span>
            </div>
          </div>
          <div className="sidebar-version">MULTIMODAL · PRODUCT LISTING AI</div>
        </div>
      </aside>

      {mobileMenu && (
        <button
          className="mobile-overlay"
          onClick={() => setMobileMenu(false)}
          aria-label="Close navigation"
        />
      )}

      <main className="main-area">
        <header className="top-header">
          <div className="header-left">
            <button
              className="mobile-menu-button"
              onClick={() => setMobileMenu(true)}
              aria-label="Open menu"
            >
              <Menu size={21} />
            </button>
            <div className="header-titles">
              <div className="header-eyebrow">
                MULTIMODAL <span>/</span> WORKSPACE
              </div>
              <h1>Multimodal Product Listing Generator</h1>
            </div>
          </div>
          <div className="header-right">
            <div className="ai-provider">
              <span className="provider-dot" />
              <span>Claude AI connected</span>
            </div>
            <div className="profile-avatar" aria-label="Multimodal workspace">
              M
            </div>
          </div>
        </header>

        <div className="page-content">
          {activeTab === "upload" && (
            <>
              <section className="welcome-section">
                <div>
                  <div className="section-kicker">
                    <Sparkles size={14} />
                    INTELLIGENT CATALOGUE WORKSPACE
                  </div>
                  <h2>Create product listings with confidence.</h2>
                  <p>
                    Convert product images and seller specifications into
                    structured, SEO-ready catalogue content.
                  </p>
                </div>
                <div className="welcome-meta">
                  <span className="welcome-meta-icon">
                    <Activity size={17} />
                  </span>
                  <span>
                    <strong>AI workflow</strong>
                    <small>Image to catalogue</small>
                  </span>
                </div>
              </section>

              <section className="workspace-grid">
                <form className="surface upload-card" onSubmit={handleUpload}>
                  <div className="card-heading">
                    <div className="heading-icon">
                      <PackagePlus size={19} />
                    </div>
                    <div>
                      <h3>Product information</h3>
                      <p>Enter the product details and upload an image.</p>
                    </div>
                    <span className="required-note">* Required</span>
                  </div>

                  <div className="form-fields">
                    <div className="field-group full-field">
                      <label htmlFor="sku">Product SKU <span>*</span></label>
                      <input
                        id="sku"
                        name="sku"
                        value={form.sku}
                        onChange={handleChange}
                        placeholder="e.g. PRODUCT-1001"
                        minLength={2}
                        maxLength={50}
                        required
                      />
                    </div>

                    <div className="field-group">
                      <label htmlFor="specification_1">Specification 01 <span>*</span></label>
                      <input
                        id="specification_1"
                        name="specification_1"
                        value={form.specification_1}
                        onChange={handleChange}
                        placeholder="e.g. Stainless steel"
                        maxLength={500}
                        required
                      />
                    </div>
                    <div className="field-group">
                      <label htmlFor="specification_2">Specification 02 <span>*</span></label>
                      <input
                        id="specification_2"
                        name="specification_2"
                        value={form.specification_2}
                        onChange={handleChange}
                        placeholder="e.g. Silver colour"
                        maxLength={500}
                        required
                      />
                    </div>
                    <div className="field-group">
                      <label htmlFor="specification_3">Specification 03 <span>*</span></label>
                      <input
                        id="specification_3"
                        name="specification_3"
                        value={form.specification_3}
                        onChange={handleChange}
                        placeholder="e.g. Reusable water bottle"
                        maxLength={500}
                        required
                      />
                    </div>
                    <div className="field-group">
                      <label htmlFor="brand_voice">Brand voice</label>
                      <select
                        id="brand_voice"
                        name="brand_voice"
                        value={form.brand_voice}
                        onChange={handleChange}
                      >
                        <option>Professional</option>
                        <option>Friendly</option>
                        <option>Luxury</option>
                        <option>Minimalist</option>
                        <option>Persuasive</option>
                      </select>
                    </div>

                    <div className="field-group full-field">
                      <label>Product image <span>*</span></label>
                      <label className={`image-dropzone ${image ? "has-image" : ""}`} htmlFor="product-image">
                        {preview ? (
                          <img className="image-preview" src={preview} alt="Selected product preview" />
                        ) : (
                          <div className="image-upload-icon"><Upload size={22} /></div>
                        )}
                        <strong>{image ? image.name : "Choose a product image"}</strong>
                        <span>{image ? "Image selected · Click to replace" : "Drag and drop is not enabled · Browse to select JPEG, PNG or WEBP"}</span>
                        <small>Maximum file size: 5 MB</small>
                        <input
                          id="product-image"
                          type="file"
                          accept="image/jpeg,image/png,image/webp"
                          onChange={handleImageChange}
                        />
                      </label>
                    </div>
                  </div>

                  {error && (
                    <div className="error-message">
                      <AlertCircle size={17} />
                      {error}
                    </div>
                  )}

                  <button className="generate-button" type="submit" disabled={loading}>
                    {loading ? (
                      <>
                        <span className="spinner" />
                        Generating product listing...
                      </>
                    ) : (
                      <>
                        <Sparkles size={17} />
                        Generate product listing
                        <ArrowUpRight size={17} />
                      </>
                    )}
                  </button>
                  <p className="form-footnote">
                    <ShieldCheck size={14} />
                    Your request is processed by the configured AI backend.
                  </p>
                </form>

                <div className="right-column">
                  <section className="surface pipeline-card">
                    <div className="card-heading">
                      <div className="heading-icon"><Cpu size={19} /></div>
                      <div>
                        <h3>Processing workflow</h3>
                        <p>Six stages from image to listing.</p>
                      </div>
                    </div>
                    <div className="pipeline-list">
                      {pipeline.map((item, index) => (
                        <div className="pipeline-step" key={item}>
                          <div className="step-number">{String(index + 1).padStart(2, "0")}</div>
                          <span>{item}</span>
                          <ChevronRight size={15} className="step-arrow" />
                        </div>
                      ))}
                    </div>
                    <div className="pipeline-footer">
                      <div>
                        <span>GENERATIVE AI PROVIDER</span>
                        <strong>Anthropic Claude</strong>
                      </div>
                      <div className="claude-badge">VISION + AI</div>
                    </div>
                  </section>

                  <section className="surface tip-card">
                    <div className="tip-icon"><ImageIcon size={20} /></div>
                    <div>
                      <strong>Make every input count</strong>
                      <p>
                        Use a clear product image and accurate seller
                        specifications. Visual analysis cannot independently
                        verify materials or certifications.
                      </p>
                    </div>
                  </section>

                  <section className="trust-card">
                    <div className="trust-icon"><ShieldCheck size={18} /></div>
                    <div>
                      <strong>Human oversight built in</strong>
                      <span>Restricted claims can be routed for review before use.</span>
                    </div>
                  </section>
                </div>
              </section>

              {result && (
                <section className="surface result-card">
                  <div className="result-top">
                    <div>
                      <div className="success-kicker"><CheckCircle2 size={16} /> PROCESSING COMPLETED</div>
                      <h2>{result.sku}</h2>
                      <p>{result.message}</p>
                    </div>
                    <div className="result-actions">
                      <span className="result-pill">Uploaded</span>
                      <button className="download-button" type="button" onClick={downloadResult}>
                        <Download size={15} /> Export JSON
                      </button>
                    </div>
                  </div>

                  <div className="result-section">
                    <h3><FileText size={18} /> Generated product listing</h3>
                    <h2>{result.generated_listing?.product_title}</h2>
                    <p>{result.generated_listing?.short_description}</p>
                    <h4>Product description</h4>
                    <p>{result.generated_listing?.product_description}</p>
                    <h4>Key features</h4>
                    <ul>
                      {result.generated_listing?.bullet_points?.map((point, index) => (
                        <li key={index}>{point}</li>
                      ))}
                    </ul>
                    <h4>SEO keywords</h4>
                    <div className="keyword-list">
                      {result.generated_listing?.seo_keywords?.map((keyword) => (
                        <span key={keyword}>{keyword}</span>
                      ))}
                    </div>
                  </div>

                  <div className="result-data-grid">
                    {[
                      ["Catalogue attributes", result.catalogue_attributes],
                      ["Claim validation", result.claim_validation],
                      ["Cost tracking", result.cost_tracking],
                      ["Human review", result.human_review],
                    ].map(([title, data]) => (
                      <div className="result-data" key={title}>
                        <h4>{title}</h4>
                        <pre>{JSON.stringify(data, null, 2)}</pre>
                      </div>
                    ))}
                  </div>
                </section>
              )}
            </>
          )}

          {activeTab === "batch" && (
            <>
              <section className="welcome-section">
                <div>
                  <div className="section-kicker">
                    <Layers3 size={14} />
                    BULK CATALOGUE PROCESSING
                  </div>
                  <h2>Batch Product Processing</h2>
                  <p>
                    Process multiple product images and specifications through
                    the existing Claude-powered catalogue workflow.
                  </p>
                </div>
                <div className="welcome-meta">
                  <span className="welcome-meta-icon"><Activity size={17} /></span>
                  <span><strong>Batch workflow</strong><small>Up to 50 products</small></span>
                </div>
              </section>

              <section className="surface batch-card">
                <div className="batch-heading">
                  <div>
                    <h3>Batch product information</h3>
                    <p>Each product needs a unique SKU, three specifications, and one image.</p>
                  </div>
                  <span className="batch-count">{batchItems.length} / 50 products</span>
                </div>

                <form onSubmit={handleBatchUpload}>
                  {batchItems.map((item, index) => (
                    <div className="batch-product-row" key={index}>
                      <div className="batch-row-heading">
                        <strong>Product {String(index + 1).padStart(2, "0")}</strong>
                        {batchItems.length > 1 && (
                          <button
                            type="button"
                            className="batch-remove"
                            onClick={() => removeBatchItem(index)}
                            disabled={batchLoading}
                          >
                            Remove
                          </button>
                        )}
                      </div>

                      <div className="batch-fields">
                        <div className="field-group">
                          <label htmlFor={`batch-sku-${index}`}>Product SKU *</label>
                          <input
                            id={`batch-sku-${index}`}
                            value={item.sku}
                            onChange={(event) => updateBatchItem(index, "sku", event.target.value)}
                            placeholder="e.g. PRODUCT-1001"
                            minLength={2}
                            maxLength={50}
                            required
                            disabled={batchLoading}
                          />
                        </div>

                        <div className="field-group">
                          <label htmlFor={`batch-spec1-${index}`}>Specification 01 *</label>
                          <input
                            id={`batch-spec1-${index}`}
                            value={item.specification_1}
                            onChange={(event) => updateBatchItem(index, "specification_1", event.target.value)}
                            placeholder="e.g. Stainless steel"
                            maxLength={500}
                            required
                            disabled={batchLoading}
                          />
                        </div>

                        <div className="field-group">
                          <label htmlFor={`batch-spec2-${index}`}>Specification 02 *</label>
                          <input
                            id={`batch-spec2-${index}`}
                            value={item.specification_2}
                            onChange={(event) => updateBatchItem(index, "specification_2", event.target.value)}
                            placeholder="e.g. Silver colour"
                            maxLength={500}
                            required
                            disabled={batchLoading}
                          />
                        </div>

                        <div className="field-group">
                          <label htmlFor={`batch-spec3-${index}`}>Specification 03 *</label>
                          <input
                            id={`batch-spec3-${index}`}
                            value={item.specification_3}
                            onChange={(event) => updateBatchItem(index, "specification_3", event.target.value)}
                            placeholder="e.g. Reusable water bottle"
                            maxLength={500}
                            required
                            disabled={batchLoading}
                          />
                        </div>

                        <div className="field-group">
                          <label htmlFor={`batch-voice-${index}`}>Brand voice</label>
                          <select
                            id={`batch-voice-${index}`}
                            value={item.brand_voice}
                            onChange={(event) => updateBatchItem(index, "brand_voice", event.target.value)}
                            disabled={batchLoading}
                          >
                            <option>Professional</option>
                            <option>Friendly</option>
                            <option>Luxury</option>
                            <option>Minimalist</option>
                            <option>Persuasive</option>
                          </select>
                        </div>

                        <div className="field-group">
                          <label htmlFor={`batch-image-${index}`}>Product image *</label>
                          <input
                            id={`batch-image-${index}`}
                            className="batch-file-input"
                            type="file"
                            accept="image/jpeg,image/png,image/webp"
                            onChange={(event) => updateBatchItem(index, "image", event.target.files?.[0] || null)}
                            required
                            disabled={batchLoading}
                          />
                          <span className="batch-file-name">
                            {item.image ? item.image.name : "JPEG, PNG or WEBP · Maximum 5 MB"}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}

                  <div className="batch-actions">
                    <button
                      type="button"
                      className="batch-add-button"
                      onClick={addBatchItem}
                      disabled={batchItems.length >= 50 || batchLoading}
                    >
                      + Add another product
                    </button>
                    <button className="generate-button batch-submit" type="submit" disabled={batchLoading}>
                      {batchLoading ? <><span className="spinner" /> Processing batch...</> : <><Layers3 size={17} /> Process {batchItems.length} product(s) <ArrowUpRight size={17} /></>}
                    </button>
                  </div>
                </form>

                {batchError && <div className="error-message"><AlertCircle size={17} />{batchError}</div>}
              </section>

              {batchResult && (
                <section className="surface batch-results">
                  <div className="result-top">
                    <div>
                      <div className="success-kicker"><CheckCircle2 size={16} /> BATCH PROCESSING COMPLETED</div>
                      <h2>Batch results</h2>
                      <p>Results returned by the backend for this submission.</p>
                    </div>
                  </div>

                  <div className="batch-summary">
                    <div><span>Total products</span><strong>{batchResult.total_products}</strong></div>
                    <div><span>Successful</span><strong>{batchResult.successful_products}</strong></div>
                    <div><span>Failed</span><strong>{batchResult.failed_products}</strong></div>
                  </div>

                  <div className="batch-result-list">
                    {batchResult.results?.map((item, index) => (
                      <div className="batch-result-item" key={`${item.sku}-${index}`}>
                        <div><strong>{item.sku}</strong><p>{item.message}</p></div>
                        <span className={item.status === "success" ? "batch-status-success" : "batch-status-failed"}>
                          {item.status}
                        </span>
                      </div>
                    ))}
                  </div>
                </section>
              )}
            </>
          )}

          {activeTab === "reviews" && (
            <>
              <section className="welcome-section">
                <div>
                  <div className="section-kicker"><ClipboardCheck size={14} /> HUMAN QUALITY CONTROL</div>
                  <h2>Review generated product listings.</h2>
                  <p>Inspect flagged claims and record an approval or rejection decision before the listing is used.</p>
                </div>
                <div className="welcome-meta">
                  <span className="welcome-meta-icon"><Activity size={17} /></span>
                  <span><strong>Review queue</strong><small>{reviews.length} records loaded</small></span>
                </div>
              </section>

              <section className="review-toolbar surface">
                <div>
                  <h3>Review queue</h3>
                  <p>Choose a record to inspect its generated listing and detected claims.</p>
                </div>
                <div className="review-toolbar-actions">
                  <div className="review-filter">
                    <button className={reviewFilter === "pending" ? "review-filter-active" : ""} onClick={() => { setSelectedReview(null); setReviewComment(""); setReviewFilter("pending"); }} type="button">Pending</button>
                    <button className={reviewFilter === "all" ? "review-filter-active" : ""} onClick={() => { setSelectedReview(null); setReviewComment(""); setReviewFilter("all"); }} type="button">All reviews</button>
                  </div>
                  <button className="secondary-button" type="button" onClick={() => loadReviews(reviewFilter)} disabled={reviewLoading}>
                    <Activity size={15} /> Refresh
                  </button>
                </div>
              </section>

              {reviewError && <div className="error-message"><AlertCircle size={17} />{reviewError}</div>}
              {reviewNotice && <div className="review-notice"><CheckCircle2 size={17} />{reviewNotice}</div>}

              <section className="review-layout">
                <div className="surface review-queue">
                  <div className="review-panel-heading">
                    <h3>{reviewFilter === "pending" ? "Pending reviews" : "All review records"}</h3>
                    <span>{reviews.length}</span>
                  </div>
                  {reviewLoading ? (
                    <div className="review-empty"><span className="spinner review-spinner" />Loading review records...</div>
                  ) : reviews.length === 0 ? (
                    <div className="review-empty">
                      <ClipboardCheck size={25} />
                      <strong>No review records found</strong>
                      <p>Products flagged by the claim guardrail will appear here.</p>
                    </div>
                  ) : (
                    <div className="review-list">
                      {reviews.map((item) => (
                        <button type="button" className={`review-list-item ${selectedReview?.sku === item.sku ? "review-list-selected" : ""}`} key={item.sku} onClick={() => openReview(item.sku)}>
                          <span className="review-list-copy">
                            <strong>{item.sku}</strong>
                            <small>{item.generated_listing?.product_title || "Generated product listing"}</small>
                          </span>
                          <span className={`review-status review-status-${String(item.review_status || "pending").toLowerCase().replace(/[^a-z]/g, "-")}`}>
                            {(item.review_status || "pending").replaceAll("_", " ")}
                          </span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div className="surface review-detail">
                  {!selectedReview ? (
                    <div className="review-empty review-detail-empty">
                      <FileText size={27} />
                      <strong>Select a product to review</strong>
                      <p>Review details and detected claims will appear here.</p>
                    </div>
                  ) : (
                    <>
                      <div className="review-detail-heading">
                        <div>
                          <div className="section-kicker">PRODUCT REVIEW</div>
                          <h3>{selectedReview.sku}</h3>
                          <p>{selectedReview.generated_listing?.product_title || "Generated product listing"}</p>
                        </div>
                        <span className={`review-status review-status-${String(selectedReview.review_status || "pending").toLowerCase().replace(/[^a-z]/g, "-")}`}>
                          {(selectedReview.review_status || "pending").replaceAll("_", " ")}
                        </span>
                      </div>
                      <div className="review-content-section">
                        <h4>Short description</h4>
                        <p>{selectedReview.generated_listing?.short_description || "No short description available."}</p>
                        <h4>Product description</h4>
                        <p>{selectedReview.generated_listing?.product_description || "No product description available."}</p>
                        <h4>Key features</h4>
                        {selectedReview.generated_listing?.bullet_points?.length ? (
                          <ul>{selectedReview.generated_listing.bullet_points.map((point, index) => <li key={index}>{point}</li>)}</ul>
                        ) : <p>No key features available.</p>}
                      </div>
                      <div className="review-claims">
                        <h4><ShieldCheck size={16} /> Claim validation</h4>
                        <p>{selectedReview.claim_validation?.message || "No claim validation message available."}</p>
                        {selectedReview.claim_validation?.detected_claims?.length ? (
                          <div className="review-claim-list">
                            {selectedReview.claim_validation.detected_claims.map((claim, index) => (
                              <div className="review-claim" key={`${claim.claim}-${index}`}>
                                <strong>{claim.claim}</strong>
                                <span>{claim.claim_type || "Restricted claim"} · {claim.source || "Source not specified"}</span>
                              </div>
                            ))}
                          </div>
                        ) : <span className="review-no-claims">No detected restricted claims.</span>}
                      </div>
                      <div className="review-decision">
                        <label htmlFor="review-comment">Reviewer comment</label>
                        <textarea id="review-comment" value={reviewComment} onChange={(event) => setReviewComment(event.target.value)} placeholder="Add a reason, evidence note, or review comment..." rows={3} disabled={reviewSaving || selectedReview.review_status === "approved" || selectedReview.review_status === "rejected"} />
                        {selectedReview.review_status === "pending" || selectedReview.review_status === "requires_review" ? (
                          <div className="review-decision-actions">
                            <button type="button" className="review-reject-button" disabled={reviewSaving} onClick={() => submitReviewDecision("rejected")}>{reviewSaving ? "Saving..." : "Reject listing"}</button>
                            <button type="button" className="review-approve-button" disabled={reviewSaving} onClick={() => submitReviewDecision("approved")}>{reviewSaving ? "Saving..." : "Approve listing"}</button>
                          </div>
                        ) : <p className="review-locked-note">This review has already been completed.</p>}
                      </div>
                    </>
                  )}
                </div>
              </section>
            </>
          )}

          {activeTab === "costs" && (
            <>
              <section className="welcome-section">
                <div>
                  <div className="section-kicker"><Wallet size={14} /> USAGE & COST MONITORING</div>
                  <h2>AI usage and cost tracking.</h2>
                  <p>Review token consumption, estimated AI costs, and request totals returned by the backend.</p>
                </div>
                <div className="welcome-meta">
                  <span className="welcome-meta-icon"><Activity size={17} /></span>
                  <span><strong>Cost summary</strong><small>Live backend data</small></span>
                </div>
              </section>
              <section className="surface batch-card">
                <div className="batch-heading">
                  <div><h3>Usage summary</h3><p>Values are retrieved from the existing cost-summary endpoint.</p></div>
                  <button className="secondary-button" type="button" onClick={loadCostSummary} disabled={costLoading}>
                    <Activity size={15} /> {costLoading ? "Refreshing..." : "Refresh"}
                  </button>
                </div>
                {costError && <div className="error-message"><AlertCircle size={17} />{costError}</div>}
                {costLoading && !costSummary ? (
                  <div className="review-empty"><span className="spinner review-spinner" />Loading cost summary...</div>
                ) : costSummary ? (
                  <>
                    <div className="batch-summary">
                      <div><span>Total input tokens</span><strong>{Number(costSummary.total_input_tokens ?? costSummary.input_tokens ?? 0).toLocaleString()}</strong></div>
                      <div><span>Total output tokens</span><strong>{Number(costSummary.total_output_tokens ?? costSummary.output_tokens ?? 0).toLocaleString()}</strong></div>
                      <div><span>Total tokens</span><strong>{Number(costSummary.total_tokens ?? 0).toLocaleString()}</strong></div>
                      <div><span>Estimated cost</span><strong>${Number(costSummary.total_estimated_cost ?? costSummary.estimated_cost ?? 0).toFixed(6)}</strong></div>
                      <div><span>API requests</span><strong>{Number(costSummary.total_requests ?? costSummary.requests ?? 0).toLocaleString()}</strong></div>
                    </div>
                    <div className="result-data-grid">
                      <div className="result-data">
                        <h4>Backend cost summary</h4>
                        <pre>{JSON.stringify(costSummary, null, 2)}</pre>
                      </div>
                    </div>
                  </>
                ) : !costError ? <div className="review-empty">No cost summary data returned by the backend.</div> : null}
              </section>
            </>
          )}

          {activeTab === "overview" && (
            <>
              <section className="welcome-section">
                <div>
                  <div className="section-kicker"><LayoutDashboard size={14} /> WORKSPACE OVERVIEW</div>
                  <h2>Your product catalogue at a glance.</h2>
                  <p>Monitor AI processing activity, review requirements, and usage from one workspace.</p>
                </div>
                <div className="welcome-meta">
                  <span className="welcome-meta-icon"><Activity size={17} /></span>
                  <span><strong>Live workspace data</strong><small>Retrieved from your backend</small></span>
                </div>
              </section>

              {overviewError && <div className="error-message"><AlertCircle size={17} />{overviewError}</div>}

              <section className="overview-metrics">
                <div className="surface overview-metric">
                  <span className="overview-metric-icon"><PackagePlus size={18} /></span>
                  <span className="overview-metric-label">Products processed</span>
                  <strong>{Number(costSummary?.total_products ?? 0).toLocaleString()}</strong>
                  <small>Recorded by the AI backend</small>
                </div>
                <div className="surface overview-metric">
                  <span className="overview-metric-icon"><Activity size={18} /></span>
                  <span className="overview-metric-label">AI requests</span>
                  <strong>{Number(costSummary?.total_requests ?? costSummary?.requests ?? 0).toLocaleString()}</strong>
                  <small>Total recorded API requests</small>
                </div>
                <div className="surface overview-metric">
                  <span className="overview-metric-icon"><Wallet size={18} /></span>
                  <span className="overview-metric-label">Estimated AI cost</span>
                  <strong>${Number(costSummary?.total_estimated_cost ?? costSummary?.estimated_cost ?? 0).toFixed(6)}</strong>
                  <small>Based on backend cost tracking</small>
                </div>
                <div className="surface overview-metric">
                  <span className="overview-metric-icon"><ClipboardCheck size={18} /></span>
                  <span className="overview-metric-label">Pending reviews</span>
                  <strong>{overviewPending.length}</strong>
                  <small>Listings awaiting a decision</small>
                </div>
              </section>

              <section className="overview-main-grid">
                <div className="surface overview-panel">
                  <div className="overview-panel-heading">
                    <div><h3>Workspace modules</h3><p>Continue working in any integrated module.</p></div>
                  </div>
                  <div className="overview-module-list">
                    <button type="button" className="overview-module-item" onClick={() => selectTab("upload")}>
                      <span className="overview-module-icon"><PackagePlus size={18} /></span>
                      <span><strong>Product Upload</strong><small>Generate a listing from one product image.</small></span>
                      <ChevronRight size={17} />
                    </button>
                    <button type="button" className="overview-module-item" onClick={() => selectTab("batch")}>
                      <span className="overview-module-icon"><Layers3 size={18} /></span>
                      <span><strong>Batch Processing</strong><small>Submit and process up to 50 products.</small></span>
                      <ChevronRight size={17} />
                    </button>
                    <button type="button" className="overview-module-item" onClick={() => { setReviewFilter("pending"); selectTab("reviews"); }}>
                      <span className="overview-module-icon"><ClipboardCheck size={18} /></span>
                      <span><strong>Human Review</strong><small>Inspect flagged claims and record decisions.</small></span>
                      <ChevronRight size={17} />
                    </button>
                    <button type="button" className="overview-module-item" onClick={() => selectTab("costs")}>
                      <span className="overview-module-icon"><Wallet size={18} /></span>
                      <span><strong>Cost Tracking</strong><small>View token usage and estimated AI costs.</small></span>
                      <ChevronRight size={17} />
                    </button>
                  </div>
                </div>

                <div className="surface overview-panel">
                  <div className="overview-panel-heading">
                    <div><h3>Pending review queue</h3><p>Products requiring human attention.</p></div>
                    <button type="button" className="overview-text-button" onClick={() => { setReviewFilter("pending"); selectTab("reviews"); }}>View queue <ArrowUpRight size={14} /></button>
                  </div>
                  {overviewLoading ? (
                    <div className="review-empty"><span className="spinner review-spinner" />Loading dashboard data...</div>
                  ) : overviewPending.length ? (
                    <div className="overview-pending-list">
                      {overviewPending.slice(0, 5).map((item) => (
                        <button type="button" className="overview-pending-item" key={item.sku} onClick={() => { setReviewFilter("pending"); setSelectedReview(null); selectTab("reviews"); }}>
                          <span><strong>{item.sku}</strong><small>{item.generated_listing?.product_title || "Generated product listing"}</small></span>
                          <span className="review-status review-status-pending">{(item.review_status || "pending").replaceAll("_", " ")}</span>
                        </button>
                      ))}
                    </div>
                  ) : (
                    <div className="overview-no-pending"><CheckCircle2 size={22} /><strong>No pending reviews</strong><span>New listings flagged by the claim guardrail will appear here.</span></div>
                  )}
                </div>
              </section>

              <section className="overview-bottom-row">
                <div className="surface overview-workflow">
                  <div><h3>AI listing workflow</h3><p>From product image to review-ready catalogue content.</p></div>
                  <div className="overview-workflow-steps">
                    {pipeline.map((item, index) => (
                      <div className="overview-workflow-step" key={item}>
                        <span>{String(index + 1).padStart(2, "0")}</span>{item}
                      </div>
                    ))}
                  </div>
                </div>
                <div className="surface overview-refresh">
                  <span className="overview-refresh-icon"><Activity size={20} /></span>
                  <h3>Dashboard data</h3>
                  <p>Refresh to retrieve the latest usage totals and pending review count from the backend.</p>
                  <button type="button" className="secondary-button" onClick={loadOverview} disabled={overviewLoading}>
                    <Activity size={15} /> {overviewLoading ? "Refreshing..." : "Refresh dashboard"}
                  </button>
                </div>
              </section>
            </>
          )}
        </div>

        <footer className="page-footer">
          <span>© 2026 Multimodal Product Listing Generator</span>
          <span>Multimodal Product Listing Generator</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
