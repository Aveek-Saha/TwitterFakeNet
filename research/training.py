"""Device selection and shared chronological training loop."""
import torch
from torch.nn import functional as F


def device_for(name):
    device = torch.device(name)
    if device.type == 'cuda':
        if not torch.cuda.is_available():
            raise RuntimeError('CUDA unavailable. Check the PyTorch build and WSL access to /dev/dxg. '
                               'CPU training requires an explicit --device cpu.')
        print(torch.cuda.get_device_name(device), 'torch', torch.__version__, 'CUDA', torch.version.cuda,
              flush=True)
    return device


def fit(net, x, y, split, seed, objective=F.binary_cross_entropy_with_logits,
        probabilities=torch.sigmoid, binary=lambda y:y):
    """All arrays, minibatch indices, parameters and optimizer state stay on device."""
    device = y.device
    net = net.to(device)
    train, val, test = (torch.as_tensor(ix,device=device) for ix in split)
    # Keep the historical CPU pilot's RNG sequence for exact reproduction.
    gen = torch.Generator(device=device).manual_seed(seed) if device.type=='cuda' else None
    opt = torch.optim.AdamW(net.parameters(), lr=.006, fused=device.type=='cuda')
    best, state = float('inf'), None
    for _ in range(12):
        net.train()
        order = torch.randperm(len(train),generator=gen,device=device)
        for batch in train[order].split(512):
            opt.zero_grad(set_to_none=True)
            loss = objective(net(*(a[batch] for a in x)),y[batch])
            loss.backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            logits = net(*(a[val] for a in x))
            if device.type=='cpu' and logits.ndim==1:
                score = F.binary_cross_entropy_with_logits(logits,y[val]).item()
            else:
                p = probabilities(logits)
                if p.ndim == 2:
                    p = p[:,-1]
                score = F.binary_cross_entropy(p,binary(y[val])).item()
            if score < best:
                best = score
                state = {k:v.clone() for k,v in net.state_dict().items()}
    if state is None:
        raise RuntimeError('No finite validation score')
    net.load_state_dict(state)
    with torch.no_grad():
        return probabilities(net(*(a[test] for a in x))).cpu().numpy()
