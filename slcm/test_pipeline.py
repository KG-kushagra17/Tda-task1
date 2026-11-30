from rag_slcm.document_loader import extract_from_pptx, extract_from_image
from rag_slcm.rag_engine import CourseKnowledgeBase

with open("sample_materials/ML_Lecture_Slides.pptx", "rb") as f:
    pptx_units = extract_from_pptx(f.read(), "ML_Lecture_Slides.pptx")

print(f"Extracted {len(pptx_units)} slides.")
for u in pptx_units:
    print(f" - {u.identifier}: {u.title} ({len(u.text_content)} chars)")

with open("sample_materials/neural_network_diagram.png", "rb") as f:
    img_units = extract_from_image(f.read(), "neural_network_diagram.png")
print(f"Extracted {len(img_units)} images: {img_units[0].identifier}")

kb = CourseKnowledgeBase()
kb.add_units(pptx_units)
kb.add_units(img_units)

ctx, retrieved = kb.get_context_for_query("What is the cost function for linear regression?")
print("\nRetrieval query: 'What is the cost function for linear regression?'")
print(f"Retrieved {len(retrieved)} units:")
for r in retrieved:
    print(f" -> {r.identifier}")
