# GitHub upload steps (Windows)

## 1. Create the GitHub repository

On GitHub:
- New repository
- Name: `bayesian-market-making`
- Visibility: Public
- Do **not** initialize it with a README, .gitignore, or license

## 2. Open PowerShell in this folder

In Windows Explorer, open the `bayesian-market-making` folder.
Click the address bar, type `powershell`, and press Enter.

## 3. Run these commands

```powershell
git init
git add .
git commit -m "Initial release: Bayesian market-making simulator"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/bayesian-market-making.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

## 4. Optional GitHub Pages

After pushing:
- Repository → Settings → Pages
- Source: Deploy from a branch
- Branch: `main`
- Folder: `/docs`

This can publish the recruiter-facing `docs/index.html` as a web page.

## 5. Before putting it on your CV

Be able to explain:
- why a customer buy raises the posterior fair value;
- how Bayes' rule enters the order-flow update;
- why positive inventory shifts reservation price downward;
- why wider spreads reduce liquidity-trader arrivals in the model;
- what the main limitations are;
- what you would change to make the simulator more realistic.
