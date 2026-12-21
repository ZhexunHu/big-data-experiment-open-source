# 对比实验用：HOG 特征保留 3 位小数（原脚本用 %.1f，量化误差较大）
import numpy as np
import matplotlib.pyplot as plt
import os
from sklearn.model_selection import train_test_split
from skimage.feature import hog

data_dir = "RawDataset"


def _get_label(pic_name):
    set_str = pic_name.strip("Locate{}.jpg")
    label = set_str[-set_str[::-1].index(","):]
    return int(label) - 1


def _get_pic_data(dir_name):
    pic_names = os.listdir(dir_name)
    img_arrs, labels = [], []
    for pic_name in pic_names:
        imgarr = plt.imread(dir_name + "/" + pic_name)
        img_arr = hog(imgarr, cells_per_block=(2, 2))
        label = _get_label(pic_name)
        img_arrs.append(img_arr)
        labels.append(label)
    return img_arrs, labels


def load_raw():
    x, y = _get_pic_data(data_dir)
    x = [i.reshape(1764) for i in x]
    return np.array(x), np.array(y)


x, y = load_raw()
print("load data successful", x.shape, y.shape)

x_train, x_test, y_train, y_test = train_test_split(x, y, random_state=42)

train_df = np.concatenate((x_train, np.expand_dims(y_train, 1)), 1)
test_df = np.concatenate((x_test, np.expand_dims(y_test, 1)), 1)

np.savetxt("src/train3.csv", train_df, delimiter=",", fmt="%.3f")
np.savetxt("src/test3.csv", test_df, delimiter=",", fmt="%.3f")
print("data saved successful")
