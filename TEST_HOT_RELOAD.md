# 🔥 Hot Reload Test Guide

This guide demonstrates that hot reload is working properly.

## Test 1: Basic Hot Reload

1. **Start the server:**

   ```bash
   make dev
   ```

2. **Make a test request** (in a new terminal):

   ```bash
   curl -X POST http://localhost:8000/api/project-tax-refund \
     -H "Content-Type: application/json" \
     -d '{
       "gross_pay": 3000.00,
       "federal_tax_withheld": 450.00,
       "pay_period_start": "2024-10-01",
       "pay_period_end": "2024-10-15",
       "pay_frequency": "biweekly",
       "filing_status": "single"
     }'
   ```

3. **Edit a file** - Add a comment to `src/profit/finance/projections.py`:

   ```python
   # This comment will trigger a reload!
   ```

4. **Watch the server terminal** - You should see:

   ```
   WatchFiles detected changes in 'src/profit/finance/projections.py'. Reloading...
   INFO:     Shutting down
   INFO:     Application shutdown complete.
   INFO:     Started server process [XXXXX]
   INFO:     Waiting for application startup.
   INFO:     Application startup complete.
   ```

5. **Make the same request again** - Server responds immediately with changes applied!

---

## Test 2: Logging Test

1. **Make a request** and watch the server logs:

   ```bash
   curl -s -X POST http://localhost:8000/api/project-tax-refund \
     -H "Content-Type: application/json" \
     -d '{
       "gross_pay": 5000.00,
       "federal_tax_withheld": 750.00,
       "pay_period_start": "2024-11-01",
       "pay_period_end": "2024-11-15",
       "pay_frequency": "biweekly",
       "filing_status": "married_joint"
     }' | jq '.projection'
   ```

2. **Expected logs in server terminal:**
   ```
   INFO - Received tax refund request: gross_pay=$5000.0, filing_status=married_joint, frequency=biweekly
   INFO - Starting tax refund projection for paystub: gross_pay=$5000.0, frequency=biweekly, filing_status=married_joint
   INFO - Annualized values: gross=$130,000.00, withheld=$19,500.00
   INFO - Calculating Taxable Income: gross_income=$130,000.00, filing_status='married_joint', year=2025
   INFO - Retrieved standard deduction: $30,000.00
   INFO - Taxable Income Calculation: $130,000.00 - $30,000.00 = $100,000.00
   INFO - Tax projection completed using year: 2025
   INFO - Tax refund calculation successful: PROJECTED REFUND $XXXX.XX
   ```

---

## Test 3: No More "Address in Use" Errors

1. **Start the server:**

   ```bash
   make dev
   ```

2. **Try to start again without stopping** (in a new terminal):

   ```bash
   make dev
   ```

3. **Expected behavior:**
   - First server gets killed automatically
   - New server starts successfully
   - No "Address already in use" error!

---

## Test 4: Cache Clearing

1. **Check for cache files:**

   ```bash
   find . -name "__pycache__" -type d
   ```

2. **Clean them:**

   ```bash
   make clean
   ```

3. **Verify they're gone:**
   ```bash
   find . -name "__pycache__" -type d
   ```
   Should return nothing!

---

## ✅ Success Indicators

Your dev environment is working perfectly if you see:

1. ✅ Server starts without "Address in use" errors
2. ✅ File changes trigger automatic reload
3. ✅ Logs appear in the console for every request
4. ✅ Changes to code take effect immediately
5. ✅ `make clean` removes all cache files
6. ✅ `make kill-server` frees port 8000

---

## 🚀 Development Workflow

The ideal development workflow is now:

```bash
# Morning: Start the server
make dev

# Throughout the day: Edit code
# - Files auto-reload on save
# - Logs show in real-time
# - No manual restarts needed

# If something seems stuck:
make clean && make dev

# End of day: Server stops with Ctrl+C
```

---

## 📚 Quick Reference

| Command            | Purpose                             |
| ------------------ | ----------------------------------- |
| `make dev`         | Start server with hot reload        |
| `make clean`       | Clear Python cache                  |
| `make kill-server` | Free port 8000                      |
| `./dev.sh`         | Alternative way to start dev server |
| `Ctrl+C`           | Stop the server                     |

---

## 🎯 What Changed vs Before

### Before (Problems)

- ❌ Multiple duplicate files causing import confusion
- ❌ "Address already in use" errors
- ❌ No hot reload - manual restarts required
- ❌ Caching issues - changes not appearing
- ❌ No logging visibility

### After (Fixed!)

- ✅ Clean, organized file structure
- ✅ Automatic port cleanup
- ✅ Hot reload on every save
- ✅ Cache auto-cleaned
- ✅ Detailed logging for debugging

**You're all set for efficient development! 🎉**
