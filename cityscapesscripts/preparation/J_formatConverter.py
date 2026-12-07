# Added by Jun-Young Cha (2021) for dental panoramic radiographs.
# Based on cityscapesScripts (https://github.com/mcordts/cityscapesScripts) at commit aeb7b825; see license.txt.


import json, os

COCOFORM_OBJ_DET_ANNOJSON_FORTRAIN_LOADPATH_J           = "/content/datasetsJ/panopticSeg_dentPanoJ/from_cocoannotator_for_panopticSegJ_forTrain.json"

COCOFORM_OBJ_DET_ANNOJSON_FORVAL_LOADPATH_J             = "/content/datasetsJ/panopticSeg_dentPanoJ/from_cocoannotator_for_panopticSegJ_forVal.json"

COCOFORM_OBJ_DET_ANNOJSON_FORHUMANEVAL_LOADPATH_J       = "/content/datasetsJ/panopticSeg_dentPanoJ/from_cocoannotator_for_panopticSegJ_forHumanEval.json"


CITYSCAPESFORM_POLYGONSJSON_FORTRAIN_SAVEDIRPATH_J      = "/content/datasetsJ/panopticSeg_dentPanoJ/gt/train"

CITYSCAPESFORM_POLYGONSJSON_FORVAL_SAVEDIRPATH_J        = "/content/datasetsJ/panopticSeg_dentPanoJ/gt/val"

CITYSCAPESFORM_POLYGONSJSON_FORHUMANEVAL_SAVEDIRPATH_J  = "/content/datasetsJ/panopticSeg_dentPanoJ/gt/forHumanEval_thisIsNotGT"


from pathlib import Path
for setName, json_loadpath, polygonsjson_savedirpath in \
    [("train",          COCOFORM_OBJ_DET_ANNOJSON_FORTRAIN_LOADPATH_J,       CITYSCAPESFORM_POLYGONSJSON_FORTRAIN_SAVEDIRPATH_J), \
     ("val",            COCOFORM_OBJ_DET_ANNOJSON_FORVAL_LOADPATH_J,         CITYSCAPESFORM_POLYGONSJSON_FORVAL_SAVEDIRPATH_J), \
     ("forHumanEval",   COCOFORM_OBJ_DET_ANNOJSON_FORHUMANEVAL_LOADPATH_J,   CITYSCAPESFORM_POLYGONSJSON_FORHUMANEVAL_SAVEDIRPATH_J)]:

    print(f'j) for \"{setName}\" set, converting the \"initial\" annotation json to ~~polygons.json...')

    Path(polygonsjson_savedirpath).mkdir(parents=False, exist_ok=True)

    try:
        with open(json_loadpath) as f:
            coco_obj_det_anno = json.load(f)
    except FileNotFoundError:
        print(f"j) file not found!!: {json_loadpath}")

    catId2catName = {cat["id"]: cat["name"] for cat in coco_obj_det_anno["categories"]}

    imgId2imgFileName = {img["id"]: img["file_name"] for img in coco_obj_det_anno["images"]}
    bugCatImgFileName2bugCatIds = {}

    imgId2csObjects = {}
    for annotation in coco_obj_det_anno["annotations"]:

        if not annotation["category_id"] in catId2catName:
            bugCatImgFileName = imgId2imgFileName[annotation["image_id"]]
            if bugCatImgFileName in bugCatImgFileName2bugCatIds:
                bugCatImgFileName2bugCatIds[bugCatImgFileName].append(annotation["category_id"])
            else:
                bugCatImgFileName2bugCatIds[bugCatImgFileName] = [annotation["category_id"]]
            continue

        for oneCocoPolygon in annotation["segmentation"]:
            csPolygon = [[x,y] for x,y in zip(oneCocoPolygon[0::2], oneCocoPolygon[1::2])]
            csObject = {
                "label": catId2catName[annotation["category_id"]],
                "polygon": csPolygon,
            }
            if annotation["image_id"] not in imgId2csObjects:
                imgId2csObjects[annotation["image_id"]] = [csObject]
            else:
                imgId2csObjects[annotation["image_id"]].append(csObject)

    print(f'j) images with bugs and their bug categories: {bugCatImgFileName2bugCatIds}')

    for imgDict in coco_obj_det_anno["images"]:
        cs_polygonsJson_dict = {
            "imgHeight": imgDict["height"],
            "imgWidth": imgDict["width"],
            "objects": imgId2csObjects[imgDict["id"]]
        }
        savePathJ = os.path.join(polygonsjson_savedirpath, \
            os.path.splitext(imgDict["file_name"])[0] + '_polygons.json')
        with open(savePathJ, 'w') as f:
            json.dump(cs_polygonsJson_dict, f)


    print(f'j) finished converting.\n\
    {len(coco_obj_det_anno["images"])} images were converted from [COCO obj det format] to [cityscapes ~~polygons.json]')
    print('-----------------------------------------------')
