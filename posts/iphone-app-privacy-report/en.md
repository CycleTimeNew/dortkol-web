---
title: How to read the iPhone App Privacy Report
description: Turn on App Privacy Report, understand its four sections, tell a normal entry from an odd one, and see how it differs from the App Store privacy label.
date: 2026-12-31
slug: iphone-app-privacy-report
keywords: app privacy report, iphone app privacy report, app privacy report domains, app tracking iphone, app privacy label
section: iPhone basics
---
**App Privacy Report is a log on your iPhone of which apps used your location, camera, contacts, and other data in the past seven days, and which internet domains they contacted. Turn it on in Settings, Privacy & Security, App Privacy Report. It starts empty and fills up as you use your apps.**

It is one of the few privacy tools that shows what happened, and not what a company says will happen. It also takes some reading. A long list of unfamiliar domains looks alarming and usually is not, while the entry that deserves a question can be a single line.

## Turning it on

You need iOS 15.2 or later. Open Settings, tap Privacy & Security, scroll to App Privacy Report, and tap Turn On App Privacy Report. [Apple's support page](https://support.apple.com/en-us/102188) adds a few facts that shape how you use it:

- It only records from the moment you turn it on. There is no history to look back at.
- The data is encrypted and stored only on your device.
- Turning it off deletes what it collected.
- Visits in a browser's private browsing mode are left out.

Give it a normal week before you judge anything. A report read after ten minutes shows only the apps you opened to test it.

## The four sections

[table: What each part of App Privacy Report shows, per Apple Support, checked December 2026]
| Section | What it lists | A good question to ask |
|---|---|---|
| Data & Sensor Access | Each time an app used a permission such as location, camera, microphone, photos, or contacts | Was I using the app at that time? |
| App Network Activity | Domains that an app contacted | Do I recognize the app's own service? |
| Website Network Activity | Domains contacted by sites you opened inside apps | Did I open that site? |
| Most Contacted Domains | The domains contacted most often across apps | Which apps share this domain? |

Tap an app in the first section and you see times, not just a count. That is the most useful detail in the whole report.

## Reading an entry

Start with sensors, because the question is concrete. Suppose a weather app shows ten location entries. If you allowed location While Using the App and the times match when you checked the forecast, that is the permission working as you set it. If you allowed Always, entries at 3 a.m. may be a scheduled refresh. It is not a hidden breach, but you can decide that a weather app does not need it.

Now suppose a photo editor lists Contacts. There may be a reason, such as a share feature, but you can test it. Turn the permission off and see whether anything you use stops working. You can [change access for each app](https://support.apple.com/guide/iphone/control-access-to-information-in-apps-iph251e92810/ios) under the same Privacy & Security menu. For location there is a middle setting: turn off [Precise Location](https://support.apple.com/guide/iphone/control-the-location-information-you-share-iph3dd5f9be/ios) and the app gets only an approximate area.

Apple's own apps may show Contacts entries too. The support page explains that Notes, Calendar, and Fitness use contact names and photos for features on the device.

One limit is easy to miss. Apple states that an entry means the app *accessed* the data. It does not show that the developer collected it. A camera app reads the camera to show you a picture. Nothing in the report says whether the picture left the phone.

## Domains are harder

An ordinary app talks to several servers. Expect to see some of these:

- the company's own address, for your account and content
- a content delivery network, for images and video
- a service for crash reports or usage analytics
- an advertising network, if the app shows ads
- Apple's servers

So the count alone tells you little. A news app with ads will contact many domains. A calculator with no ads, no account, and no sync has far less reason to. The comparison that helps is between what the app does and who it talks to.

Most Contacted Domains answers another question. Tap a domain and you see which of your apps contacted it. If six unrelated apps use the same address, it probably belongs to an analytics or advertising provider, and that company is in a position to receive data from all six. The report cannot tell you what was sent, because it shows the address and not the contents.

## The report is not the privacy label

Every App Store page has a privacy section, often called the privacy label. It answers a different question.

The label is a statement by the developer. [Apple's definitions](https://developer.apple.com/app-store/app-privacy-details/) say "collect" means sending data off the device so that it can be kept longer than needed to answer the request in real time. The developer must include what third-party partners collect too. Data that is processed only on the phone does not count.

The report is a record by the phone. It shows access and connections, with no word on purpose.

Researchers have compared labels with reality and found gaps. The abstracts of two such papers are useful here. A 2022 study of 1,687 apps from the German App Store found that [at least 276 sent data they had not declared](https://petsymposium.org/popets/2022/popets-2022-0119.php). A 2024 study compared labels with privacy policies for 474,669 apps, and among those labeled Data Not Collected, [97 percent had a policy that suggested otherwise](https://petsymposium.org/popets/2024/popets-2024-0111.php). The authors of the second study point to template policies and confusion over definitions as possible causes, so a mismatch is not proof of bad intent. Both studies looked at earlier versions of the store.

Using the two together works well. Read the label before you install. Check the report after a week. If the label says no data is collected and the report shows an advertising domain, you have a specific question to send to the developer.

## Tracking is a third thing

"Tracking" on iPhone has a narrow meaning: linking your activity across other companies' apps and websites. An app must ask first. You can see who asked, or stop all requests, in Settings, Privacy & Security, [Tracking](https://support.apple.com/guide/iphone/control-app-tracking-permissions-iph4f4cbd242/ios). Turning off Allow Apps to Request to Track refuses new requests automatically.

Saying no to tracking does not stop an app from contacting its own servers, and it does not remove ads. You will still see domains in the report afterward.

## A 10-minute review

1. Open Data & Sensor Access and read the top five apps. For each, check whether the times match your use.
2. Remove one permission you cannot explain. Use the app for a few days and see if you miss it.
3. Look up the most contacted domain you do not recognize. Search for the name with the word "analytics" or "CDN".
4. Delete apps you have not opened in months. An app that is gone contacts nobody.
5. Leave the report on and come back next month.

Deleting an app does not delete an account you made with it. For that you need the app's own account page. If the app had a paid plan, [cancel the subscription](/blog/cancel-iphone-subscriptions/) as well.

We have a stake in this, since we make apps. Vakit, our prayer time app, has no ads and keeps its records on the phone, and we have explained our reasons in [utility apps without an account](/blog/utility-apps-without-an-account/). You do not have to take our word for it. Turn on the report, use the app for a week, and read the lines.
