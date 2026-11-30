# Komms miner release key

The SHA-256 of the public key that signs Komms miner releases.

*Updated 30 November 2026*

## The hash

The SHA-256 of `release.pub` is:

```text
b8f33d956400c4f3b55c66328bc1caba52c79bcd774f2db6b7e1390391a1bcd7
```

## Check your copy

On your server, run this in the folder where you downloaded `release.pub`:

```sh
sha256sum release.pub
```

The result must be exactly the hash above. Stop if it is not, and ask in the Komms Miners channel before you install anything. This page is kept separately from the download server, so a change to the download cannot change both.
