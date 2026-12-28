Subject: Re: Q1 API gateway migration window

Hi Nadia,

Yes, the legacy staging endpoint will stay online through 2027-01-24, so it will be available for your QA suite's regression runs up to that date.

The webhook signature header isn't changing during the cutover. It stays `X-Kestrel-Signature`, and the SHA-256 signing is unchanged.

Thanks,
Alex
