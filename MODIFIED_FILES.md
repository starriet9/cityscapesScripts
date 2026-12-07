# Files changed in this fork

This fork adapts cityscapesScripts to panoptic segmentation of dental panoramic radiographs. It is the code used in
*Panoptic Segmentation on Panoramic Radiographs: Deep Learning-Based Segmentation of Various Structures Including Maxillary Sinus and Mandibular Canal*
(J. Clin. Med. 2021, https://doi.org/10.3390/jcm10122577). I wrote the changes in March and April 2021 and release them here with my working notes removed.
The code tour in the main repository explains them in more detail:
https://github.com/starriet9/automated-dental-radiograph-analysis/blob/main/paper2/README.md

- Upstream: https://github.com/mcordts/cityscapesScripts, commit `aeb7b82531f86185ce287705be28f452ba3ddbb8`
- License: unchanged, see `license.txt`
- Each modified or added file starts with a two-line notice stating that I changed it.
- "Based on" in the table means that I copied an upstream file and adapted the copy.
- Because the label table in `helpers/labels.py` is replaced by the dental classes, this fork no longer evaluates the Cityscapes dataset itself.

| File | Status | What changed |
|---|---|---|
| `cityscapesscripts/evaluation/evalInstanceLevelSemanticLabeling.py` | modified | Raises an error if a stuff class appears among the instance predictions. |
| `cityscapesscripts/evaluation/evalPanopticSemanticLabelingJ.py` | added | Copy of `evalPanopticSemanticLabeling.py` adapted to the dental file names. Not used by the pipeline. |
| `cityscapesscripts/evaluation/evalPixelLevelSemanticLabelingJ.py` | added | Pixel-level evaluator for the dental classes: IoU, instance-level IoU with per-class average sizes, confusion matrix with class priors and its plot; based on `evalPixelLevelSemanticLabeling.py`. |
| `cityscapesscripts/evaluation/evalPixelLevelSemanticLabelingJ_calculateAvgClassSizeJ.py` | added | Computes the average instance size per class from the ground truth, for the instance-level IoU weights. |
| `cityscapesscripts/helpers/annotation.py` | modified | Polygons are drawn in a fixed class order, so that overlapping structures are layered the same way in every image. |
| `cityscapesscripts/helpers/labels.py` | modified | The Cityscapes label table is replaced by eight dental classes in five categories, with the background as a scored class. |
| `cityscapesscripts/preparation/J_createInstanceImgs.py` | added | Writes the instance-id PNGs for the dental folder layout; based on `createTrainIdInstanceImgs.py`. |
| `cityscapesscripts/preparation/J_createLabelImgs_color.py` | added | Writes color label PNGs for visual checks; based on `createTrainIdLabelImgs.py`. |
| `cityscapesscripts/preparation/J_createPanopticImgs.py` | added | Writes the COCO-panoptic PNGs and JSON, with the background as a segment; based on `createPanopticImgs.py`. |
| `cityscapesscripts/preparation/J_createTrainIdLabelImgs.py` | added | Writes the trainId label PNGs for the dental folder layout; based on `createTrainIdLabelImgs.py`. |
| `cityscapesscripts/preparation/J_formatConverter.py` | added | Converts the COCO-Annotator exports (train, val and the second human annotation) into one Cityscapes polygon JSON file per image. |
| `cityscapesscripts/preparation/json2instanceImg.py` | modified | The background is the `unlabeled_Label` class. |
| `cityscapesscripts/preparation/json2labelImg.py` | modified | The background is the `unlabeled_Label` class (trainId and color encodings). |
| `setup.py` | modified | Reads `README.md` as UTF-8. |
