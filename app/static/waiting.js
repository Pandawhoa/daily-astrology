"use strict";
document.addEventListener("submit", function(event) {
  const form=event.target;
  if (!(form instanceof HTMLFormElement) || form.method.toLowerCase()!=="post") return;
  if (form.dataset.pending==="1") { event.preventDefault(); return; }
  form.dataset.pending="1";
  const status=document.createElement("p");
  status.className="waiting-status";
  status.setAttribute("role","status");
  status.textContent="正在為你整理星象指引……";
  form.appendChild(status);
});
window.addEventListener("pageshow",function(){
  document.querySelectorAll("form[data-pending]").forEach(form=>delete form.dataset.pending);
  document.querySelectorAll(".waiting-status").forEach(node=>node.remove());
});
