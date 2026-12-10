"""Download the Push-T demonstrations (206 human episodes with block keypoints) from Hugging Face."""
from huggingface_hub import hf_hub_download, list_repo_files
REPO = 'lerobot/pusht_keypoints'
for f in list_repo_files(REPO, repo_type='dataset'):
    if f.startswith('data/') and f.endswith('.parquet') or f == 'meta/info.json':
        print(hf_hub_download(REPO, f, repo_type='dataset', local_dir='data_kp'))
