const formatBRL = (value) => new Intl.NumberFormat("pt-BR", { style:"currency", currency:"BRL", maximumFractionDigits:0 }).format(value);
const formatNumber = (value) => new Intl.NumberFormat("pt-BR").format(value);
let data;

async function load() {
  data = await fetch("dashboard-data.json").then(r => r.json());
  populateFilters();
  bindNavigation();
  render();
  document.getElementById("footerMeta").textContent =
    `${data.meta.source}  |  ${data.meta.date_start} to ${data.meta.date_end}`;
  document.getElementById("dateBadge").textContent =
    `${data.meta.date_start} – ${data.meta.date_end}`;
}

function populateFilters() {
  const months = document.getElementById("monthFilter");
  data.monthly_sales.forEach(row => months.add(new Option(row.month, row.month)));
  const categories = document.getElementById("categoryFilter");
  data.categories.forEach(row => categories.add(new Option(row.category, row.category)));
  const states = document.getElementById("stateFilter");
  data.states.forEach(row => states.add(new Option(row.state, row.state)));
  ["monthFilter","categoryFilter","stateFilter"].forEach(id =>
    document.getElementById(id).addEventListener("change", render)
  );
}

function bindNavigation() {
  const pageTitles = {
    overview: "Executive Overview",
    products: "Product & Seller",
    geography: "Geographic Analytics",
    customers: "Customer Analytics",
    operations: "Payments & Operations"
  };
  document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
      document.querySelectorAll(".nav-item").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
      button.classList.add("active");
      document.getElementById(button.dataset.page).classList.add("active");
      document.getElementById("pageTitle").textContent = pageTitles[button.dataset.page];
    });
  });
}

function selectedCategoryRows() {
  const category = document.getElementById("categoryFilter").value;
  return category === "all" ? data.categories : data.categories.filter(r => r.category === category);
}

function selectedStateRows() {
  const state = document.getElementById("stateFilter").value;
  return state === "all" ? data.states : data.states.filter(r => r.state === state);
}

function selectedMonthRows() {
  const month = document.getElementById("monthFilter").value;
  return month === "all" ? data.monthly_sales : data.monthly_sales.filter(r => r.month === month);
}

function render() {
  if (!data) return;
  const months = selectedMonthRows();
  const categories = selectedCategoryRows();
  const states = selectedStateRows();
  const categoryRevenue = categories.reduce((s,r) => s + r.revenue, 0);
  const stateRevenue = states.reduce((s,r) => s + r.revenue, 0);
  const monthRevenue = months.reduce((s,r) => s + r.revenue, 0);
  const monthOrders = months.reduce((s,r) => s + r.orders, 0);
  const filteredRevenue = data.categories.length && categoryRevenue && document.getElementById("categoryFilter").value !== "all"
    ? categoryRevenue : monthRevenue || data.kpis.merchandise_revenue;
  const revenue = filteredRevenue;
  const orders = document.getElementById("monthFilter").value !== "all" ? monthOrders : data.kpis.total_orders;

  document.getElementById("kpiRevenue").textContent = formatBRL(revenue);
  document.getElementById("kpiRevenueNote").textContent = "Eligible merchandise sales";
  document.getElementById("kpiOrders").textContent = formatNumber(orders);
  document.getElementById("kpiOrdersNote").textContent = "Distinct order_id";
  document.getElementById("kpiCustomers").textContent = formatNumber(data.kpis.unique_customers);
  document.getElementById("kpiCustomersNote").textContent = "Distinct customer_unique_id";
  document.getElementById("kpiAOV").textContent = formatBRL(revenue / (orders || 1));

  document.getElementById("kpiUnits").textContent = formatNumber(data.kpis.units_sold);
  document.getElementById("kpiFreight").textContent = formatBRL(data.kpis.freight_value);
  const topCategory = categories.slice().sort((a,b) => b.revenue-a.revenue)[0];
  document.getElementById("kpiTopCategory").textContent = topCategory ? topCategory.category : "—";
  document.getElementById("kpiTopCategoryNote").textContent = topCategory ? formatBRL(topCategory.revenue) : "";
  document.getElementById("kpiSellers").textContent = formatNumber(data.sellers.length);

  document.getElementById("custUnique").textContent = formatNumber(data.kpis.unique_customers);
  document.getElementById("custRepeat").textContent = formatNumber(data.kpis.repeat_customers);
  document.getElementById("custRepeatRate").textContent = `${data.kpis.repeat_purchase_rate.toFixed(2)}%`;
  document.getElementById("custAvgOrders").textContent = (data.kpis.total_orders / data.kpis.unique_customers).toFixed(2);

  document.getElementById("kpiPayment").textContent = formatBRL(data.kpis.payment_value);
  document.getElementById("kpiDelivery").textContent = `${data.kpis.average_delivery_days.toFixed(1)} days`;
  document.getElementById("kpiOnTime").textContent = `${data.kpis.on_time_rate.toFixed(1)}%`;
  document.getElementById("kpiStatuses").textContent = formatNumber(data.order_statuses.reduce((s,r)=>s+r.orders,0));

  lineChart("monthlyChart", months, "month", "revenue", "#4e79d9");
  horizontalBars("categoryChart", categories.slice(0,10), "category", "revenue", "#17a673", true);
  horizontalBars("productChart", data.products, "product_id", "revenue", "#816bd8", true);
  horizontalBars("sellerChart", data.sellers, "seller_id", "revenue", "#4e79d9", true);
  horizontalBars("stateChart", states.slice(0,20), "state", "revenue", "#17a673", true);
  horizontalBars("cityChart", data.cities, "city", "revenue", "#e9a23b", true);
  horizontalBars("customerStateChart", states.slice(0,12), "state", "customers", "#816bd8", true);
  horizontalBars("reviewChart", data.review_scores, "score", "reviews", "#e9a23b", false);
  horizontalBars("paymentChart", data.payments, "method", "value", "#17a673", true);
  horizontalBars("statusChart", data.order_statuses, "status", "orders", "#4e79d9", false);
}

function svgElement(parent, tag, attrs = {}) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attrs).forEach(([key,value]) => node.setAttribute(key,value));
  parent.appendChild(node);
  return node;
}

function lineChart(id, rows, xKey, yKey, color) {
  const host = document.getElementById(id);
  host.innerHTML = "";
  if (!rows.length) { host.textContent = "No matching data"; return; }
  const w = host.clientWidth || 700, h = host.clientHeight || 330;
  const m = {top:15,right:18,bottom:38,left:64};
  const iw = w-m.left-m.right, ih=h-m.top-m.bottom;
  const svg = svgElement(host,"svg",{width:w,height:h,viewBox:`0 0 ${w} ${h}`});
  const max = Math.max(...rows.map(r=>r[yKey])) * 1.12;
  for(let i=0;i<=4;i++){
    const y=m.top+ih-(i/4)*ih;
    svgElement(svg,"line",{x1:m.left,y1:y,x2:w-m.right,y2:y,class:"grid-line"});
    const text=svgElement(svg,"text",{x:m.left-8,y:y+3,"text-anchor":"end",class:"tick"});
    text.textContent=formatBRL(max*i/4).replace("R$","").trim();
  }
  const points=rows.map((r,i)=>{
    const x=m.left+(rows.length===1?iw/2:(i/(rows.length-1))*iw);
    const y=m.top+ih-(r[yKey]/max)*ih;
    return [x,y];
  });
  if(rows.length>1){
    svgElement(svg,"path",{d:`M ${points.map(p=>p.join(" ")).join(" L ")}`,fill:"none",stroke:color,"stroke-width":2.5});
  }
  points.forEach((p,i)=>{
    svgElement(svg,"circle",{cx:p[0],cy:p[1],r:3.5,fill:"#fff",stroke:color,"stroke-width":2});
    if(i===0 || i===points.length-1 || rows.length<=12){
      const label=svgElement(svg,"text",{x:p[0],y:h-m.bottom+23,"text-anchor":"middle",class:"tick"});
      label.textContent=rows[i][xKey].slice(0,7);
    }
  });
}

function horizontalBars(id, rows, labelKey, valueKey, color, currency) {
  const host = document.getElementById(id);
  host.innerHTML = "";
  if (!rows.length) { host.textContent = "No matching data"; return; }
  const w = Math.max(host.clientWidth || 500, 280), h = host.clientHeight || 330;
  const m = {top:8,right:70,bottom:8,left:145};
  const ih = h-m.top-m.bottom;
  const iw = Math.max(w-m.left-m.right, 20);
  const svg = svgElement(host,"svg",{width:w,height:h,viewBox:`0 0 ${w} ${h}`});
  const max = Math.max(...rows.map(r=>r[valueKey])) || 1;
  const rowH = Math.min(34, ih/rows.length);
  rows.slice(0, Math.floor(ih/rowH)).forEach((r,i)=>{
    const y=m.top+i*rowH;
    const label=svgElement(svg,"text",{x:m.left-8,y:y+rowH/2+3,"text-anchor":"end",class:"bar-label"});
    label.textContent=String(r[labelKey]).length>19 ? String(r[labelKey]).slice(0,18)+"…" : r[labelKey];
    svgElement(svg,"rect",{x:m.left,y:y+5,width:iw,height:rowH-10,rx:4,fill:"#f1f4f8"});
    const bw=(r[valueKey]/max)*iw;
    svgElement(svg,"rect",{x:m.left,y:y+5,width:Math.max(bw,2),height:rowH-10,rx:4,fill:color});
    const value=svgElement(svg,"text",{x:w-m.right+62,y:y+rowH/2+3,"text-anchor":"end",class:"value-label"});
    value.textContent=currency ? formatBRL(r[valueKey]) : formatNumber(r[valueKey]);
  });
}

window.addEventListener("resize", () => render());
load();
