---
title: App privacy labels and Google's Data safety section, compared
description: What the App Store privacy label and Google Play's Data safety section tell you, what both leave out by design, and a two-minute check before you install an app.
date: 2027-01-01
slug: app-privacy-label-vs-data-safety
keywords: app privacy label, google play data safety, app store privacy label, is this app safe, data not collected meaning
section: Privacy
---
**Both stores show a privacy summary before you install an app. On the App Store it is called App Privacy, and on Google Play it is called Data safety. In both cases the developer fills it in. It is the best quick check you have, but it is a statement by the company, not the result of an inspection.**

We publish apps in both stores. This is how we would read the two pages as users.

## The same question, asked differently

[table: How the two summaries are built, from Apple and Google documentation, checked January 2027]
| | App Store privacy label | Google Play Data safety |
|---|---|---|
| Who writes it | The developer | The developer |
| Main groups | Used to track you, linked to you, not linked to you | Collected, shared |
| What "collected" means | Sent off the device and kept [longer than needed to answer the request](https://developer.apple.com/app-store/app-privacy-details/) | [Retrieved off your device](https://support.google.com/googleplay/answer/11416267?hl=en) |
| Security details | Not part of the label | Encryption in transit, and how to ask for deletion |
| Purpose of each data type | Shown in the details | Shown in the details |

Apple's strength is the idea of **linking**. It tells you whether the data is tied to your identity. Google's strength is **sharing and deletion**. It tells you whether data goes to other companies and how you can have it removed.

If an app is in both stores, read both pages. Each one answers something the other does not ask.

## What does "Data Not Collected" mean?

Not that the app touches nothing. It means nothing is sent away and kept.

Apple gives an example: an app that uses your location [only on the device](https://developer.apple.com/app-store/app-privacy-details/) has not "collected" it and does not need to list it. Google uses the same principle. So a prayer times app or a compass can ask for your location, show no location on the label, and be telling the truth.

This is why the permission question and the label can seem to disagree. The permission says what an app can **see**. The label says what it **sends and keeps**.

## What the rules leave out

These gaps are written into the rules. They are not tricks, but you should know them.

- **Short-lived processing.** Google does not require a developer to list data that is held [only in memory](https://support.google.com/googleplay/answer/11416267?hl=en) to answer one request, such as a location used to fetch the weather. Apple's definition has a similar exception.
- **Service providers.** On Google Play, passing data to a company that processes it for the developer does not have to be shown as "shared." A cloud host is the usual example.
- **Transfers you agree to.** If the app explains clearly what it will send and you accept, Google does not require it under "shared."
- **End-to-end encryption.** Google treats data that only the sender and receiver can read as not collected.
- **Optional forms.** Apple lets developers leave out some data that you type into a form yourself on rare occasions, such as a feedback message, if strict conditions are met.

An app that sends a photo to a server for processing and then deletes it may therefore show less than you expect. The privacy policy is where that should be explained.

## Can you trust it?

Partly. Google looks at the form during app review, but says that review is not designed to verify it, and that it [cannot make determinations on behalf of developers](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en) about how they handle data, and that developers alone are responsible for its accuracy. It can act when it discovers a mismatch. Apple also says developers are [responsible for keeping their answers accurate](https://developer.apple.com/app-store/app-privacy-details/), and they can change them without releasing an update.

There is an "independent security review" badge on some Google Play pages. It covers security practices. Google says it [does not verify the Data safety section](https://support.google.com/googleplay/answer/11416267?hl=en).

On an iPhone you can check afterward. App Privacy Report logs which sensors an app used and which domains it contacted. Comparing that log with the label is the closest thing to a test that a normal user can run. We explain it in [how to read the App Privacy Report](/blog/iphone-app-privacy-report/).

## The two-minute check

1. **Open the details, not the summary.** The summary gives categories. The details give purposes.
2. **Look for a mismatch with the job.** A flashlight that collects contacts makes no sense. A map that uses location does.
3. **Look at the purpose column.** "App functionality" is what you came for. "Third-party advertising" is what someone else came for.
4. **Find the delete option.** Apps on Google Play that let you create an account [must offer account deletion](https://support.google.com/googleplay/answer/11416267?hl=en) in the app and on the web.
5. **Read one part of the privacy policy:** how long data is kept. If you cannot find an answer in a minute, that is an answer.
6. **Deny permissions at first.** Turn them on when a feature asks and the reason is clear.

### Two apps, same label

App A says it collects an email address and crash data, for app functionality. App B lists the same two items, for advertising. On Google Play the summary can look the same. In the details they are different products: one needs an address to sign you in, the other uses it to sell or target ads. On the App Store, App B may also fall under data used to track you, if it is [linked with other companies' data for advertising](https://developer.apple.com/app-store/app-privacy-details/).

That is the difference a purpose column makes, and it is hidden one tap deeper.

## What the label will never tell you

It does not rate whether the app is good, whether its advice is right or whether the company will exist next year. A perfect label can sit on a useless app. Treat it as a filter. First remove the apps whose data use you would not accept, and then choose by quality.

The easiest label to keep honest is a short one. An app that stores your records on your phone and needs no login has little to declare, which is the case for [utility apps without an account](/blog/utility-apps-without-an-account/).

---

*General information, checked in January 2027 against Apple and Google documentation. Store rules and page layouts change. It is not a security assessment of any app.*
