# Added by Jun-Young Cha (2021) for dental panoramic radiographs.
# Based on cityscapesScripts (https://github.com/mcordts/cityscapesScripts) at commit aeb7b825; see license.txt.


import glob
import numpy as np
from PIL import Image
from cityscapesscripts.helpers.labels import labels, id2label


searchStr = "/content/datasetsJ/panopticSeg_dentPanoJ/gt/val/*_instanceIds.png"
gtList = glob.glob(searchStr)


areaSum_and_insCnt = {
}
for label in labels:
    if not label.hasInstances:
        continue
    areaSum_and_insCnt[label.name] = [0, 0]
    for fpath in gtList:
        gtImg = Image.open(fpath)
        gtArr = np.array(gtImg)
        gtArr_labelIds = gtArr//1000
        labelIds, areaSums = np.unique(gtArr_labelIds, return_counts=True)
        idx = np.where(labelIds==label.id)[0][0]
        areaSum = areaSums[idx]
        areaSum_and_insCnt[label.name][0] += areaSum
        insIds = np.unique(gtArr)
        labelIds, insCnts = np.unique(insIds//1000, return_counts=True)
        idx = np.where(labelIds==label.id)[0][0]
        insCnt = insCnts[idx]
        areaSum_and_insCnt[label.name][1] += insCnt
avgClassSizeJ = {}
for labelName, asum_inscnt in areaSum_and_insCnt.items():
    avgClassSizeJ[labelName] = asum_inscnt[0]/asum_inscnt[1]
print(f'j) avgClassSizeJ   by method 1: {avgClassSizeJ}')


areaSum_and_insCnt_2 = {
}
for label in labels:
    if label.hasInstances:
        areaSum_and_insCnt_2[label.name] = [0, 0]
for fpath in gtList:
    gtImg = Image.open(fpath)
    gtArr = np.array(gtImg)
    insIds, insAreas = np.unique(gtArr, return_counts=True)
    for insId, insArea in zip(insIds, insAreas):
        if insId//1000 == 0:
            continue
        labelName = id2label[insId//1000].name
        areaSum_and_insCnt_2[labelName][0] += insArea
        areaSum_and_insCnt_2[labelName][1] += 1
avgClassSizeJ_2 = {}
for labelName, asum_inscnt in areaSum_and_insCnt_2.items():
    avgClassSizeJ_2[labelName] = asum_inscnt[0]/asum_inscnt[1]
print(f'j) avgClassSizeJ_2 by method 2: {avgClassSizeJ_2}')
