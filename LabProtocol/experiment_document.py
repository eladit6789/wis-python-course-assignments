from copy import deepcopy

from docx import Document
from docx.shared import Inches

from protocol_document import create_protocol_document


def create_experiment_document(experiment, contexts):
    document = Document()
    section = document.sections[0]
    section.top_margin = section.bottom_margin = Inches(0.5)
    section.left_margin = section.right_margin = Inches(0.6)
    document.add_heading(experiment["name"], 0)
    for label, field in (("Background", "background"), ("Aim", "aim"),
                         ("Overall method", "method")):
        if experiment[field].strip():
            document.add_heading(label, level=1)
            document.add_paragraph(experiment[field])

    document.add_heading("Experiment steps", level=1)
    document.add_paragraph(
        "Review each protocol and confirm compatibility between steps before use. "
        "Custom steps are user-entered and have not been verified by the app."
    )
    for index, (step, context) in enumerate(zip(experiment["steps"], contexts), 1):
        if step["type"] == "custom":
            document.add_heading(f'{index}. {step["name"]}', level=1)
            document.add_paragraph("Custom step - user-entered; confirm before use.")
            document.add_paragraph(step["instructions"])
        else:
            document.add_heading(f'{index}. Cell transfection', level=1)
            protocol_document = create_protocol_document(context)
            for element in protocol_document.element.body:
                if element.tag.endswith("}sectPr"):
                    continue
                document.element.body.insert_element_before(deepcopy(element), "w:sectPr")
    return document
