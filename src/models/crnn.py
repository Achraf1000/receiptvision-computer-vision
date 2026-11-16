"""Architecture CRNN de départ pour la reconnaissance de mots (PyTorch).

Entrée attendue : tenseur [batch, 1, 32, largeur], images en niveaux de gris.
Sortie : log-probabilités [temps, batch, classes] et longueurs de séquence.
Le vocabulaire et le mapping caractères -> indices sont à définir par l'équipe.
"""
from __future__ import annotations

import torch
from torch import nn


class CRNN(nn.Module):
    def __init__(self, num_classes: int, hidden_size: int = 256) -> None:
        super().__init__()
        if num_classes < 2:
            raise ValueError("num_classes doit inclure au minimum le blank CTC et un caractère.")

        self.cnn = nn.Sequential(
            nn.Conv2d(1, 64, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),  # 32 x W -> 16 x W/2
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),  # 16 x W/2 -> 8 x W/4
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.Conv2d(256, 256, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=(2, 1), stride=(2, 1)),  # hauteur 4
            nn.Conv2d(256, 512, kernel_size=3, padding=1),
            nn.BatchNorm2d(512),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=(2, 1), stride=(2, 1)),  # hauteur 2
        )

        self.rnn = nn.LSTM(
            input_size=512 * 2,
            hidden_size=hidden_size,
            num_layers=2,
            bidirectional=True,
            dropout=0.1,
        )
        self.classifier = nn.Linear(hidden_size * 2, num_classes)

    def forward(self, images: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        if images.ndim != 4 or images.shape[1] != 1 or images.shape[2] != 32:
            raise ValueError("Entrée attendue au format [B, 1, 32, W].")

        features = self.cnn(images)  # [B, 512, 2, T]
        batch_size, channels, height, time_steps = features.shape
        if height != 2:
            raise RuntimeError(f"Hauteur de caractéristiques inattendue : {height} (attendu : 2).")

        sequence = features.permute(3, 0, 1, 2).contiguous()
        sequence = sequence.view(time_steps, batch_size, channels * height)
        sequence, _ = self.rnn(sequence)
        logits = self.classifier(sequence)
        log_probs = logits.log_softmax(dim=2)
        input_lengths = torch.full(
            size=(batch_size,),
            fill_value=time_steps,
            dtype=torch.long,
            device=images.device,
        )
        return log_probs, input_lengths
