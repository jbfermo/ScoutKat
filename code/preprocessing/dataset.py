import torch

class PrivacyDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        """
        encodings: dict with 'input_ids', 'attention_mask' (from tokenizer)
        labels: list or tensor of label integers
        """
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
