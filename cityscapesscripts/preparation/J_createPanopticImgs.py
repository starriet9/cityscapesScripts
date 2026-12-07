#!/usr/bin/env python3
# Added by Jun-Young Cha (2021) for dental panoramic radiographs.
# Based on cityscapesScripts (https://github.com/mcordts/cityscapesScripts) at commit aeb7b825; see license.txt.
#

# Converts the *instanceIds.png annotations of the Cityscapes dataset
# to COCO-style panoptic segmentation format (http://cocodataset.org/#format-data).
#
# By default with this tool uses IDs specified in labels.py. You can use flag
# --use-train-id to get train ids for categories. 'ignoreInEval' categories are
# removed during the conversion.
#
# In panoptic segmentation format image_id is used to match predictions and ground truth.
# For cityscapes image_id has form <city>_123456_123456 and corresponds to the prefix
# of cityscapes image files.
#

# python imports
from __future__ import print_function, absolute_import, division, unicode_literals
import os
import glob
import sys
import argparse
import json
import numpy as np

# Image processing
from PIL import Image

# cityscapes imports
from cityscapesscripts.helpers.csHelpers import printError
from cityscapesscripts.helpers.labels import id2label, labels


CS_ROOTDIRPATH_J = "/content/datasetsJ/panopticSeg_dentPanoJ"


# The main method
def convert2panoptic(cityscapesPath=None, outputFolder=None, useTrainId=False, setNames=["val", "train", "test"]):
    print(f'j) <inputs shoud be> cityscapesPath:None, outputFolder:None, useTrainId:False, setNames:[\'train\', \'val\']')
    print(f'j)   <actual inputs> cityscapesPath:{cityscapesPath}, outputFolder:{outputFolder}, useTrainId:{useTrainId}, setNames:{setNames}')
    # Where to look for Cityscapes
    if cityscapesPath is None:
        cityscapesPath = CS_ROOTDIRPATH_J

    if outputFolder is None:
        outputFolder = os.path.join(CS_ROOTDIRPATH_J, "gt")

    categories = []
    for label in labels:
        if label.ignoreInEval:
            continue
        categories.append({'id': int(label.trainId) if useTrainId else int(label.id),
                           'name': label.name,
                           'color': label.color,
                           'supercategory': label.category,
                           'isthing': 1 if label.hasInstances else 0})

    for setName in setNames:
        # how to search for all ground truth
        forSearchInstanceIdsPngJ   = os.path.join(cityscapesPath, "gt", setName, "*_instanceIds.png")
        # search files
        instanceIdsPngPath_list = glob.glob(forSearchInstanceIdsPngJ)
        instanceIdsPngPath_list.sort()

        files = instanceIdsPngPath_list
        # quit if we did not find anything
        if not files:
            printError(
                "j) Did not find any files for {} set using matching pattern {} !!!".format(setName, forSearchInstanceIdsPngJ)
            )
        # a bit verbose
        print("j) Converting {} annotation files(~~instanceIds.png) for {} set.".format(len(files), setName))

        trainIfSuffix = "_trainId" if useTrainId else ""
        outputBaseNameJ = "J_cocoformat_panoptic_{}{}".format(setName, trainIfSuffix)
        outAnnoJsonPathJ = os.path.join(outputFolder, "{}.json".format(outputBaseNameJ))
        print("Json file with the annotations in panoptic format will be saved in {}".format(outAnnoJsonPathJ))
        panopticFolder = os.path.join(outputFolder, outputBaseNameJ)
        if not os.path.isdir(panopticFolder):
            print("Creating folder {} for panoptic segmentation PNGs".format(panopticFolder))
            os.mkdir(panopticFolder)
        print("Corresponding segmentations in .png format will be saved in {}".format(panopticFolder))

        images = []
        annotations = []
        for progress, f in enumerate(files):

            cs_annoPng_arrJ = np.array(Image.open(f))
            print(f'j) cs_annoPng_arrJ.shape: {cs_annoPng_arrJ.shape}')

            fileName = os.path.basename(f)

            imageIdJ = fileName[:-len("_instanceIds.png")]
            inputImgFileNameJ = fileName.replace("_instanceIds.png", ".jpg")
            outAnnoPngNameJ = fileName.replace("_instanceIds.png", "_panopticAnno.png")

            # image entry, id for image is its filename without extension
            images.append({"id": imageIdJ,
                           "width": int(cs_annoPng_arrJ.shape[1]),
                           "height": int(cs_annoPng_arrJ.shape[0]),
                           "file_name": inputImgFileNameJ})

            coco_annoPng_arrJ = np.zeros(
                (cs_annoPng_arrJ.shape[0], cs_annoPng_arrJ.shape[1], 3), dtype=np.uint8
            )
            print(f'j) coco_annoPng_arrJ.shape: {coco_annoPng_arrJ.shape}')

            segmentIds = np.unique(cs_annoPng_arrJ)
            print(f'j) segmentIds = np.unique(cs_annoPng_arrJ): {np.unique(cs_annoPng_arrJ)}')
            segmsInfo = []
            for segmentId in segmentIds:
                if segmentId < 1000:
                    semanticId = segmentId
                    isCrowd = 1
                else:
                    semanticId = segmentId // 1000
                    isCrowd = 0

                labelInfo = id2label[semanticId]
                categoryId = labelInfo.trainId if useTrainId else labelInfo.id
                if labelInfo.ignoreInEval:
                    continue
                if not labelInfo.hasInstances:
                    isCrowd = 0

                mask = cs_annoPng_arrJ == segmentId

                color = [segmentId%256, segmentId%(256*256)//256, segmentId%(256*256*256)//(256*256)]
                print(f'j) id:{segmentId} -> color(RGB):{color}')

                coco_annoPng_arrJ[mask] = color

                area = np.sum(mask) # segment area computation

                # bbox computation for a segment
                hor = np.sum(mask, axis=0)
                hor_idx = np.nonzero(hor)[0]
                x = hor_idx[0]
                width = hor_idx[-1] - x + 1
                vert = np.sum(mask, axis=1)
                vert_idx = np.nonzero(vert)[0]
                y = vert_idx[0]
                height = vert_idx[-1] - y + 1
                bbox = [int(x), int(y), int(width), int(height)]

                segmsInfo.append({
                                 "id": int(segmentId),
                                 "category_id": int(categoryId),
                                 "area": int(area),
                                 "bbox": bbox,
                                 "iscrowd": isCrowd})

            annotations.append({'image_id': imageIdJ,
                                'file_name': outAnnoPngNameJ,
                                "segments_info": segmsInfo})

            Image.fromarray(coco_annoPng_arrJ).save(os.path.join(panopticFolder, outAnnoPngNameJ))

            print("\rProgress: {:>3.2f} %".format((progress + 1) * 100 / len(files)), end=' ')
            sys.stdout.flush()

        print("\nSaving the json file {}".format(outAnnoJsonPathJ))
        d = {'images': images,
             'annotations': annotations,
             'categories': categories}
        with open(outAnnoJsonPathJ, 'w') as f:
            json.dump(d, f, sort_keys=True, indent=4)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-folder",
                        dest="cityscapesPath",
                        help="path to the Cityscapes dataset 'gtFine' folder",
                        default=None,
                        type=str)
    parser.add_argument("--output-folder",
                        dest="outputFolder",
                        help="path to the output folder.",
                        default=None,
                        type=str)
    parser.add_argument("--use-train-id", action="store_true", dest="useTrainId")
    parser.add_argument("--set-names",
                        dest="setNames",
                        help="set names to which apply the function to",
                        nargs='+',
                        default=["train", "val"],
                        type=str)
    args = parser.parse_args()

    convert2panoptic(args.cityscapesPath, args.outputFolder, args.useTrainId, args.setNames)


# call the main
if __name__ == "__main__":
    main()
