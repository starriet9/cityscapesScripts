#!/usr/bin/python
# Added by Jun-Young Cha (2021) for dental panoramic radiographs.
# Based on cityscapesScripts (https://github.com/mcordts/cityscapesScripts) at commit aeb7b825; see license.txt.
#
# Converts the polygonal annotations of the Cityscapes dataset
# to images, where pixel values encode ground truth classes.
#
# The Cityscapes downloads already include such images
#   a) *color.png             : the class is encoded by its color
#   b) *labelIds.png          : the class is encoded by its ID
#   c) *instanceIds.png       : the class and the instance are encoded by an instance ID
#
# Uses the converter tool in 'json2labelImg.py'
# Uses the mapping defined in 'labels.py'
#

# python imports
from __future__ import print_function, absolute_import, division
import os, glob, sys

# cityscapes imports
from cityscapesscripts.helpers.csHelpers import printError
from cityscapesscripts.preparation.json2labelImg import json2labelImg


MYROOTDIRPATH_J = "/content/datasetsJ/panopticSeg_dentPanoJ"
forSearchAllPolygonsJson = os.path.join(MYROOTDIRPATH_J, "gt", "*", "*_polygons.json")
polygonsjson_path_list = glob.glob(forSearchAllPolygonsJson)
print(f'j) ~~polygons.json path list: {polygonsjson_path_list}')
print(f'j) type polygonsjson_path_list: {type(polygonsjson_path_list)}')


# The main method
def main():

    files = polygonsjson_path_list

    # quit if we did not find anything
    if not files:
        printError( "j) Did not find any files." )

    # a bit verbose
    print("Processing {} annotation files".format(len(files)))

    # iterate through files
    progress = 0
    print("Progress: {:>3} %".format( progress * 100 / len(files) ), end=' ')
    for f in files:
        # create the output filename
        dst = f.replace( "_polygons.json" , "_color.png" )

        # do the conversion
        try:
            json2labelImg( f , dst , "color" )
        except:
            print("Failed to convert: {}".format(f))
            raise

        # status
        progress += 1
        print("\rProgress: {:>3} %".format( progress * 100 / len(files) ), end=' ')
        sys.stdout.flush()


# call the main
if __name__ == "__main__":
    main()
