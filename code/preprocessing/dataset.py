import torch

# dataset class for loading tokenized data and labels for training/evaluation
class PrivacyDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        # store encodings and labels as instance variables
        self.encodings = encodings
        self.labels = labels
    
    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {}
        for key, val in self.encodings.items():
            # if val is already a tensor, just index it; else convert to tensor
            if torch.is_tensor(val):
                item[key] = val[idx]
            else:
                item[key] = torch.tensor(val[idx])

        # ensure label is a tensor
        if torch.is_tensor(self.labels):
            item['labels'] = self.labels[idx]
        else:
            item['labels'] = torch.tensor(self.labels[idx])

        return item
