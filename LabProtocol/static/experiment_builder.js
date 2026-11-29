(function () {
    const draftKey = "labprotocol-experiment-builder";
    const pendingKey = "labprotocol-experiment-pending";
    const message = document.getElementById("message");
    const stepsContainer = document.getElementById("steps");
    const labels = {
        jetprime: "JetPRIME", lipofectamine: "Lipofectamine 2000",
        hbs: "HBS / CaCl2", jetpei: "jetPEI / PEI"
    };
    const fields = ["name", "background", "aim", "method"];
    const emptyDraft = () => ({
        format: "labprotocol-experiment", version: 1,
        name: "", background: "", aim: "", method: "", steps: []
    });
    let draft;

    function newId() {
        let id;
        do {
            id = Date.now().toString(36) + "-" + Math.random().toString(36).slice(2);
        } while (draft.steps.some(step => step.id === id));
        return id;
    }

    function showError(text) {
        message.textContent = text;
        message.hidden = false;
        message.scrollIntoView({ block: "nearest" });
    }

    function saveDraft() {
        try {
            sessionStorage.setItem(draftKey, JSON.stringify(draft));
            return true;
        } catch (error) {
            showError("Could not save this browser-tab draft. Save an editable file before leaving: " + error.message);
            return false;
        }
    }

    function makeButton(text, handler, disabled) {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = text;
        button.disabled = disabled;
        button.addEventListener("click", handler);
        return button;
    }

    function configure(method, step) {
        if (!saveDraft()) return;
        try {
            sessionStorage.setItem(pendingKey, JSON.stringify({
                id: step ? step.id : newId(),
                method,
                editing: Boolean(step)
            }));
        } catch (error) {
            showError("Could not start the transfection step: " + error.message);
            return;
        }
        if (!step) {
            location.href = "/transfection/" + method;
            return;
        }
        const form = document.createElement("form");
        form.method = "POST";
        form.action = "/transfection/" + method;
        for (const [name, value] of [...step.fields, ["action", "edit_details"]]) {
            const input = document.createElement("input");
            input.type = "hidden";
            input.name = name;
            input.value = value;
            form.appendChild(input);
        }
        document.body.appendChild(form);
        form.submit();
    }

    function stepInput(step, key, labelText, tag) {
        const label = document.createElement("label");
        label.textContent = labelText;
        const input = document.createElement(tag);
        if (tag === "input") input.type = "text";
        input.value = step[key];
        input.addEventListener("input", () => {
            step[key] = input.value;
            saveDraft();
        });
        label.appendChild(input);
        return label;
    }

    function render() {
        fields.forEach(key => { document.getElementById(key).value = draft[key]; });
        stepsContainer.replaceChildren();
        if (!draft.steps.length) {
            stepsContainer.textContent = "No steps added yet.";
            return;
        }
        draft.steps.forEach((step, index) => {
            const card = document.createElement("div");
            card.className = "step";
            const heading = document.createElement("h3");
            heading.textContent = "Step " + (index + 1) + ": " +
                (step.type === "custom" ? "Custom method" : "Cell transfection - " + labels[step.method]);
            card.appendChild(heading);
            if (step.type === "custom") {
                card.appendChild(stepInput(step, "name", "Step name", "input"));
                card.appendChild(stepInput(step, "instructions", "Instructions", "textarea"));
            } else {
                const text = document.createElement("p");
                const nameField = step.fields.find(([key]) => key === "protocol_name");
                text.textContent = "Configured protocol: " + (nameField ? nameField[1] : labels[step.method]);
                card.appendChild(text);
                card.appendChild(makeButton("Edit transfection", () => configure(step.method, step)));
            }
            card.appendChild(makeButton("Move up", () => {
                [draft.steps[index - 1], draft.steps[index]] = [draft.steps[index], draft.steps[index - 1]];
                saveDraft(); render();
            }, index === 0));
            card.appendChild(makeButton("Move down", () => {
                [draft.steps[index + 1], draft.steps[index]] = [draft.steps[index], draft.steps[index + 1]];
                saveDraft(); render();
            }, index === draft.steps.length - 1));
            card.appendChild(makeButton("Remove", () => {
                if (!confirm("Remove this step from the experiment?")) return;
                draft.steps.splice(index, 1);
                saveDraft(); render();
            }));
            stepsContainer.appendChild(card);
        });
    }

    function download(blob, filename) {
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = filename;
        link.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    async function post(url, data) {
        const response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });
        if (!response.ok) {
            const result = await response.json();
            throw new Error(result.error || "The server could not process the experiment.");
        }
        return response;
    }

    try {
        draft = JSON.parse(sessionStorage.getItem(draftKey) || "null") || emptyDraft();
        if (!Array.isArray(draft.steps)) throw new Error("The stored draft is invalid.");
    } catch (error) {
        draft = emptyDraft();
        showError("Could not restore the browser-tab draft: " + error.message + ". Open a saved experiment file.");
    }
    fields.forEach(key => {
        document.getElementById(key).addEventListener("input", event => {
            draft[key] = event.target.value;
            saveDraft();
        });
    });
    document.getElementById("add-custom").addEventListener("click", () => {
        draft.steps.push({ id: newId(), type: "custom", name: "", instructions: "" });
        saveDraft(); render();
    });
    document.getElementById("add-transfection").addEventListener("click", () => {
        configure(document.getElementById("transfection-method").value);
    });
    document.getElementById("save-file").addEventListener("click", () => {
        const file = new Blob([JSON.stringify(draft, null, 2)], { type: "application/json" });
        if (file.size > 2 * 1024 * 1024) {
            showError("The experiment is larger than 2 MB and cannot be saved as an editable file.");
            return;
        }
        download(file,
            (draft.name.trim().replace(/[\\/:*?"<>|]/g, "_") || "experiment") + ".json");
    });
    document.getElementById("open-file").addEventListener("change", async event => {
        const file = event.target.files[0];
        if (!file) return;
        try {
            if (file.size > 2 * 1024 * 1024) throw new Error("The file is larger than 2 MB.");
            const loaded = JSON.parse(await file.text());
            await post("/experiment/validate", loaded);
            if ((fields.some(key => draft[key].trim()) || draft.steps.length) &&
                    !confirm("Opening this file replaces the current draft. Save the current experiment first if needed. Continue?")) return;
            draft = loaded;
            if (!saveDraft()) throw new Error("Could not save the opened file in this tab.");
            sessionStorage.removeItem(pendingKey);
            message.hidden = true;
            render();
        } catch (error) {
            showError("Could not open the experiment file: " + error.message);
        } finally {
            event.target.value = "";
        }
    });
    document.getElementById("download-word").addEventListener("click", async () => {
        try {
            const response = await post("/experiment/download", draft);
            download(await response.blob(),
                (draft.name.trim().replace(/[\\/:*?"<>|]/g, "_") || "experiment") + ".docx");
            message.hidden = true;
        } catch (error) {
            showError("Could not generate the Word document: " + error.message);
        }
    });
    document.getElementById("new-experiment").addEventListener("click", () => {
        if (!confirm("Start a new experiment? Save your current experiment first if you want to keep it.")) return;
        draft = emptyDraft();
        try { sessionStorage.removeItem(pendingKey); }
        catch (error) { showError("Could not clear the pending step: " + error.message); }
        saveDraft(); render();
    });
    render();
})();
