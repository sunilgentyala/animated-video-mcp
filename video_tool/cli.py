import argparse
import json
import os
from .store import Store

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",default=os.getenv("VIDEO_DATA","./data"))
    sub=parser.add_subparsers(dest="command",required=True)
    create=sub.add_parser("create");create.add_argument("spec");create.add_argument("--key",required=True)
    status=sub.add_parser("status");status.add_argument("id")
    approve=sub.add_parser("approve");approve.add_argument("id");approve.add_argument("--hash",required=True)
    worker=sub.add_parser("worker");worker.add_argument("--once",action="store_true")
    review=sub.add_parser("review");review.add_argument("id");review.add_argument("--accept",action="store_true");review.add_argument("--reject",action="store_true")
    args=parser.parse_args();store=Store(args.root)
    if args.command=="create":
        with open(args.spec) as file:spec=json.load(file)
        print(json.dumps(store.create(spec,args.key),indent=2))
    elif args.command=="status": print(json.dumps(store.get(args.id),indent=2))
    elif args.command=="approve": store.approve(args.id,args.hash)
    elif args.command=="worker":
        from .worker import worker
        worker(store,once=args.once)
    elif args.command=="review":
        if args.accept==args.reject:parser.error("Choose exactly one of --accept or --reject")
        row=store.get(args.id)
        if args.accept:
            from .render import verify
            from .security import artifact_path
            report=verify(artifact_path(store.root/"artifacts",args.id),row["spec"]["target_seconds"])
            report["human_review"]="owner_attested_via_cli"
            store.change(args.id,"ready_for_review","completed",report=report)
        else: store.change(args.id,"ready_for_review","rejected")

if __name__=="__main__": main()
