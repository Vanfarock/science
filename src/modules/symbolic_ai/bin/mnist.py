from typing import Any

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import datasets, transforms


class MNISTPairs(Dataset[tuple[torch.Tensor, torch.Tensor, int]]):
    def __init__(self, train=True):
        self.mnist = datasets.MNIST(
            "./data", train=train, download=True, transform=transforms.ToTensor()
        )

    def __len__(self):
        return len(self.mnist) // 2

    def __getitem__(self, index: Any) -> tuple[torch.Tensor, torch.Tensor, int]:
        i = int(index)
        img1, label1 = self.mnist[i * 2]
        img2, label2 = self.mnist[i * 2 + 1]
        return img1, img2, label1 + label2


class DigitCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.network = nn.Sequential(
            nn.Conv2d(1, 16, 3),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Flatten(),
            nn.Linear(32 * 5 * 5, 10),
            nn.Softmax(dim=1),
        )

    def forward(self, x):
        return self.network(x)


def get_logic_loss(
    p_d1: torch.Tensor, p_d2: torch.Tensor, target_sum: torch.Tensor
) -> torch.Tensor:
    batch_size = p_d1.shape[0]
    truth_values = torch.zeros(batch_size)

    for b in range(batch_size):
        for i in range(10):
            for j in range(10):
                if i + j == target_sum[b]:
                    truth_values[b] += p_d1[b, i] * p_d2[b, j]

    return -torch.log(truth_values + 1e-8).mean()


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = DigitCNN().to(device)
optimizer: optim.Adam = optim.Adam(model.parameters(), lr=0.001)
dataset = MNISTPairs(train=True)
train_loader = DataLoader(dataset, batch_size=32, shuffle=True)

print("Starting Training... No digit labels provided, only sums!")

for epoch in range(3):
    total_loss = 0
    for batch_idx, (img1, img2, target_sum) in enumerate(train_loader):
        img1, img2, target_sum = img1.to(device), img2.to(device), target_sum.to(device)

        optimizer.zero_grad()

        prob_d1 = model(img1)
        prob_d2 = model(img2)

        loss = get_logic_loss(prob_d1, prob_d2, target_sum)

        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        if batch_idx % 100 == 0:
            print(f"Epoch {epoch} | Batch {batch_idx} | Loss: {loss.item():.4f}")

print("Training Complete!")
