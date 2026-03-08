import os

base = r'Data\my_dataset'
total = 0
for cls in sorted(os.listdir(base)):
    path = os.path.join(base, cls)
    count = len(os.listdir(path))
    total += count
    print(f'{cls}: {count} images')

print(f'\nTotal: {total} images')
print(f'Classes: {len(os.listdir(base))}')