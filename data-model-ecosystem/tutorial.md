# Tutorial: Follow One Property from YAML to the Submission Portal

**For:** new engineers and Data Concierges who will change the CTDC data model.
**Time:** about 30 minutes.
**Safe to run:** every command only reads, or changes a file on your own computer. Nothing is published.

You will follow one real property, `platform`, the sequencing technology used to generate data. It arrived in CTDC 4.8.0. By the end you will know:

* where the model lives, and how to read a property
* how the model reaches the Data Hub, and why its allowed values take a different route
* how to choose a version number, and why

We use 4.8.0 because a released version is not supposed to change, so your results should match the ones shown here.

## Before you start

* Connect to the **NIH VPN**. Step 3 does not work without it.
* Open a terminal and check that you have `git`, `curl`, and `jq`. On a Mac, `brew install jq` adds `jq` if it is missing.
* For Step 6, run `python3 --version`. You need **3.10 or later**. The version that comes with a Mac can be older; `brew install python` adds a current one.

## Step 1. Read the blueprint

The data model is two YAML files: one lists the nodes (types of record), the other defines every property. Get a copy:

```bash
git clone https://github.com/CBIIT/ctdc-model.git
cd ctdc-model
```

Now read `platform` as it was released in 4.8.0:

```bash
git show 4.8.0:model-desc/ctdc_model_properties_file.yaml | grep -A 16 '^  platform:'
```

Find these three parts in the output:

| Part | Question it answers | Here |
|---|---|---|
| `Term:` | What does this property mean? | caDSR CDE 6347771, "Sequencing Library Platform Name" |
| `Enum:` | Which values are allowed? | The values of that same CDE |
| `useNullCDE: Yes` | Are "no answer" values allowed too? | Yes |

**Notice what is missing:** the values themselves. The file says *"use the list in CDE 6347771"* and does not copy the list. Something else has to look it up. Keep that in mind for Step 3.

## Step 2. Follow the files to the Data Hub

Every hour, at minute 29, a job copies the model files into `CBIIT/crdc-datahub-models`, which the Submission Portal reads. That repository has one branch per environment. Ask each one which CTDC version it has now:

```bash
for env in dev qa stage prod; do
  printf "%-6s " "$env"
  curl -s "https://raw.githubusercontent.com/CBIIT/crdc-datahub-models/$env/cache/content.json" \
    | jq -r '.CTDC."current-version"'
done
```

You may see a higher number for `dev` and `qa` than for `stage` and `prod`. That is normal:

* Dev and QA follow the `develop` branch.
* Stage and Prod follow the highest **release tag**.

So when `develop` is ahead of the last release, the lower environments show it first.

Now look at the Portal's own copy of `platform`:

```bash
curl -s https://raw.githubusercontent.com/CBIIT/crdc-datahub-models/prod/cache/CTDC/4.8.0/ctdc_model_properties_file.yaml \
  | grep -A 16 '^  platform:'
```

It is the same text as in Step 1. **It still has no values in it.**

## Step 3. Follow the values through MDB and STS

This is the second path. **MDB** is a database that stores every version of every CRDC model and looks up the lists they refer to. **STS** is the API that answers questions about what MDB holds.

Ask STS what `platform` allows in 4.8.0:

```bash
curl -s "https://sts.cancer.gov/v2/terms/model-pvs/CTDC/platform?version=4.8.0" \
  | jq -r '.[0].permissibleValues[].value'
```

There are the values: 26 of them, from `Illumina` and `PacBio SMRT` to `Not Reported`.

Where did 26 come from? Count the two sources:

```bash
# The CDE named in Enum:
curl -s "https://sts.cancer.gov/v2/terms/cde-pvs/6347771/1/pvs" \
  | jq '.[0].permissibleValues | length'

# The standard null values that useNullCDE adds
curl -s "https://sts.cancer.gov/v2/terms/cde-pvs/16476366/1/pvs" \
  | jq '.[0].permissibleValues | length'
```

**12 + 14 = 26.** MDB read two short instructions in the YAML and built the full list.

> **Counts differ?** caDSR can add values to a CDE without changing its version, so a count may grow over time. The sum should still match.

## Step 4. See what a submitter sees

1. Open the [Data Model Navigator](https://hub.datacommons.cancer.gov/model-navigator/CTDC) in the Submission Portal. You do not need to log in. If a government notice appears, read it and select **Continue**.
2. Select the **Table View** tab.
3. Scroll to **Next Generation Sequencing Assay** and select its **Properties** button.
4. Find `platform`. Under **Acceptable Values**, select **...show more** to see the full list.

You should see the same 26 values that STS gave you in Step 3.

The page joins the two paths: the description comes from the files (Step 2), and the list of values comes from STS (Step 3).

> The Navigator shows the latest release, not 4.8.0. If the list differs a little from yours, that is why.

**Check your understanding.** A submitter's file has these two values for `platform`. What happens to each?

1. `Illumina`
2. `Illumina NovaSeq 6000`

<details>
<summary>Answer</summary>

1. Passes: it is on the list.
2. Fails: it is a real instrument, but this list holds platforms. The fix is to correct the data, not to add the value to the list. `Illumina NovaSeq 6000` belongs in another property, `instrument_model`, where it is allowed.

</details>

## Step 5. Choose a version number

In 4.7.0 this property had a different name. Compare:

```bash
git show 4.7.0:model-desc/ctdc_model_properties_file.yaml | grep -A 23 '^  sequencing_platform:'
```

Two things changed for submitters between 4.7.0 and 4.8.0:

* The **name** went from `sequencing_platform` to `platform`.
* The **null values**, such as `Not Reported`, became allowed (`useNullCDE: Yes`).

You will also see that `Type: string` became an `Enum:` reference. That did not change the list: STS already returned the 12 values of the CDE in `Term:`. Section 3 of the guide explains why.

**Before reading on:** is this release MAJOR, MINOR, or PATCH? For each change, ask: *could a file that passed before now fail?*

<details>
<summary>Answer</summary>

* *Null values*: no. The list only grew, so this is **MINOR**.
* *The rename*: yes. A file with a `sequencing_platform` column no longer matches the model, so this starts as **MAJOR**.

The most serious change sets the number, which points to MAJOR. So why was it released as 4.8.0, a MINOR? Because **no assay data had ever been submitted to CTDC**. No submitted file could break. The Versioning Rulebook allows MINOR in that case, as long as the proof goes in the pull request.

The lesson: start from the effect on other people, then lower the number only with evidence.

</details>

## Step 6. Practice a change

Make a small edit on your own computer, check it, and throw it away.

1. Start a practice branch:

   ```bash
   git checkout develop
   git checkout -b practice
   ```

2. Install the validator, and get the current schema next to your `ctdc-model` folder:

   ```bash
   python3 -m venv ../mdf-env
   ../mdf-env/bin/pip install bento-mdf
   git clone --depth 1 https://github.com/CBIIT/bento-mdf.git ../bento-mdf
   ```

3. Check the model before touching it:

   ```bash
   ../mdf-env/bin/test_mdf --schema ../bento-mdf/schema/mdf-schema.yaml \
     model-desc/ctdc_model_file.yaml model-desc/ctdc_model_properties_file.yaml
   ```

   You should see no lines marked `ERROR`. Lines marked `INFO` are normal, including the ones that say `Ignoring enums by reference`.

4. Break it on purpose. Open `model-desc/ctdc_model_properties_file.yaml`, search for `platform:`, and change the `Req: 'No'` at the end of that property to `Req: Maybe`. Run the check again. You should get an `ERROR` line that names `'Maybe'` and its line number.

5. Throw the change away:

   ```bash
   git checkout -- model-desc
   git checkout develop
   git branch -D practice
   ```

   You can keep the `mdf-env` and `bento-mdf` folders: you will use them for real changes.

The validator catches mistakes in **form**, like this one. It cannot tell you that a value list is wrong or a version number is too low. That is what review is for, with help from the coverage check in [Data Model Tools](./tools.md).

## What you learned

* The model files and the allowed values reach the Data Hub by two paths. The files arrive within the hour; the values can take until the next day.
* `Term:` says what a property means. `Enum:` says which values are allowed. There is one catch, explained in Section 3 of the guide.
* `develop` feeds Dev and QA. The release **tag** feeds Stage and Prod.
* A version number describes the effect on other people.

**Next:** read the [guide](./guide.md), especially Section 4 (making a change) and Section 9 (troubleshooting). Then follow the [Contribution SOP](https://github.com/CBIIT/ctdc-model/blob/prod/data-model-owners/contribution-sop.md) for your first real ticket.
