const templateSelect = document.querySelector("#template-select");
const moduleNameInput = document.querySelector("#module-name");
const description = document.querySelector("#template-description");
const dynamicFields = document.querySelector("#dynamic-fields");
const form = document.querySelector("#generator-form");
const output = document.querySelector("#verilog-output");
const statusLine = document.querySelector("#status");
const filenamePill = document.querySelector("#filename-pill");
const copyButton = document.querySelector("#copy-button");
const downloadButton = document.querySelector("#download-button");

let templates = [];
let currentFilename = "output.v";

async function init() {
  setStatus("Loading templates...");
  const response = await fetch("/api/templates");
  const data = await response.json();
  templates = data.templates;
  renderTemplateOptions();
  renderFields();
  updateActionState();
  setStatus("Ready. Select a template and generate Verilog.");
}

function renderTemplateOptions() {
  templateSelect.innerHTML = "";
  const rtlGroup = document.createElement("optgroup");
  rtlGroup.label = "RTL Modules";
  const tbGroup = document.createElement("optgroup");
  tbGroup.label = "Testbenches";

  for (const template of templates) {
    const option = document.createElement("option");
    option.value = template.kind;
    option.textContent = template.label || labelFromKind(template.kind);
    if (template.kind.endsWith("_tb")) {
      tbGroup.appendChild(option);
    } else {
      rtlGroup.appendChild(option);
    }
  }

  if (rtlGroup.children.length > 0) {
    templateSelect.appendChild(rtlGroup);
  }
  if (tbGroup.children.length > 0) {
    templateSelect.appendChild(tbGroup);
  }
}

function renderFields() {
  const template = selectedTemplate();
  description.textContent = template.description;
  dynamicFields.innerHTML = "";

  for (const field of template.fields) {
    const fieldWrapper = document.createElement("label");
    fieldWrapper.className = "field";

    const labelText = document.createElement("span");
    labelText.textContent = field.label;

    const input = document.createElement("input");
    input.name = field.name;
    input.type = field.type;
    if (field.min !== undefined) {
      input.min = field.min;
    }
    input.value = field.default;
    if (field.type === "number") {
      input.inputMode = "numeric";
    }
    input.required = true;

    fieldWrapper.append(labelText, input);
    dynamicFields.appendChild(fieldWrapper);
  }

  const baseName = `module_${template.kind}`;
  moduleNameInput.value = baseName;
  currentFilename = `${baseName}.v`;
  filenamePill.textContent = currentFilename;
}

async function generate() {
  clearStatus();

  if (!validateForm()) {
    return;
  }

  const payload = {
    kind: templateSelect.value,
    name: moduleNameInput.value.trim(),
    options: readOptions(),
  };

  setStatus("Generating...");
  const response = await fetch("/api/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  const data = await response.json();
  if (!response.ok) {
    output.textContent = "";
    setStatus(data.error || "Generation failed.", true);
    updateActionState();
    return;
  }

  output.textContent = data.verilog;
  currentFilename = data.filename;
  filenamePill.textContent = currentFilename;
  setStatus("Generation complete.");
  updateActionState();
}

function readOptions() {
  const options = {};
  const inputs = dynamicFields.querySelectorAll("input");
  for (const input of inputs) {
    if (input.type === "number") {
      options[input.name] = Number.parseInt(input.value, 10);
    } else {
      options[input.name] = input.value.trim();
    }
  }
  return options;
}

function selectedTemplate() {
  return templates.find((template) => template.kind === templateSelect.value) || templates[0];
}

function labelFromKind(kind) {
  if (kind.endsWith("_tb")) {
    const base = kind.slice(0, -3);
    return `${base
      .split("_")
      .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
      .join(" ")} Testbench`;
  }
  return kind
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function validateForm() {
  const moduleName = moduleNameInput.value.trim();
  if (!moduleName) {
    setStatus("Module name is required.", true);
    moduleNameInput.focus();
    return false;
  }

  const inputs = dynamicFields.querySelectorAll("input");
  for (const input of inputs) {
    if (input.type === "number") {
      const value = Number.parseInt(input.value, 10);
      if (Number.isNaN(value) || value < Number(input.min)) {
        setStatus(`Field ${input.name} must be at least ${input.min}.`, true);
        input.focus();
        return false;
      }
    } else if (!input.value.trim()) {
      setStatus(`Field ${input.name} is required.`, true);
      input.focus();
      return false;
    }
  }

  return true;
}

function updateActionState() {
  const hasOutput = Boolean(output.textContent.trim());
  copyButton.disabled = !hasOutput;
  downloadButton.disabled = !hasOutput;
}

function setStatus(message, isError = false) {
  statusLine.textContent = message;
  statusLine.classList.toggle("error", isError);
}

function clearStatus() {
  setStatus("");
}

async function copyOutput() {
  if (!output.textContent.trim()) {
    setStatus("No generated code to copy.", true);
    return;
  }

  await navigator.clipboard.writeText(output.textContent);
  setStatus("Verilog copied to clipboard.");
}

function downloadOutput() {
  if (!output.textContent.trim()) {
    setStatus("No generated code to download.", true);
    return;
  }

  const blob = new Blob([output.textContent], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = currentFilename;
  link.click();
  URL.revokeObjectURL(url);
  setStatus("Download started.");
}

templateSelect.addEventListener("change", () => {
  renderFields();
  clearStatus();
  updateActionState();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  await generate();
});

copyButton.addEventListener("click", copyOutput);
downloadButton.addEventListener("click", downloadOutput);

init().catch((error) => {
  setStatus(error.message || "Could not start the app.", true);
});
