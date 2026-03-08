import json
with open('saved_models/cnn_classes.json') as f:
    classes = json.load(f)
print('Total classes:', len(classes))
index_to_label = [''] * len(classes)
for label, idx in classes.items():
    index_to_label[idx] = label
print('First 10:', index_to_label[:10])
print('Last 10:', index_to_label[-10:])